#!/usr/bin/env python3
"""Beat analysis for music-driven video edits.

Extracts BPM, beat grid, and drum classification from a BGM track.
Used by video-shotcraft promos and optionally by dtc-reels-editor
when the brief requests background music with beat-synced cuts.

Requires: librosa, scipy (pip install librosa scipy)
          ffmpeg/ffprobe (already in the DTC Engine)

Usage:
  beat_sync.py analyze work/music/track.mp3 --output work/music/beat_data.json
  beat_sync.py grid work/music/beat_data.json --fps 30
  beat_sync.py verify renders/promo.mp4 work/music/beat_data.json --max-error 3
  beat_sync.py --selftest
"""

import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
FPS = 30


def _require_librosa():
    try:
        import librosa
        import scipy
        return librosa, scipy
    except ImportError:
        print(
            "beat_sync: requires librosa and scipy. Install with:",
            file=sys.stderr,
        )
        print("  pip install librosa scipy", file=sys.stderr)
        print("  # or: uv pip install librosa scipy", file=sys.stderr)
        sys.exit(1)


def analyze(audio_path, sr=22050):
    """Analyze a BGM track: BPM, beat grid, drum classification.

    Returns a dict with:
      - bpm: float (least-squares fitted, not librosa's scalar estimate)
      - phase: float (seconds, beat grid origin)
      - beats: list of {t, strength, kind} dicts
      - grid_residual_ms: float (should be <= 15)
      - downbeats: list of float (seconds)
    """
    librosa, scipy = _require_librosa()
    import numpy as np

    y, sr = librosa.load(audio_path, sr=sr, mono=True)
    duration = librosa.get_duration(y=y, sr=sr)

    # --- Raw beats via librosa ---
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)

    if len(beat_times) < 4:
        raise ValueError(
            f"Too few beats detected ({len(beat_times)}); "
            "track may not have a steady rhythm"
        )

    # --- Least-squares grid fit for true BPM + phase ---
    # Don't trust librosa's scalar tempo; fit a linear model to beat positions.
    n = np.arange(len(beat_times))
    A = np.vstack([n, np.ones(len(n))]).T
    result = np.linalg.lstsq(A, beat_times, rcond=None)
    beat_interval, phase = result[0]
    bpm = 60.0 / beat_interval

    # Validate grid fit
    fitted = phase + n * beat_interval
    residuals_ms = (beat_times - fitted) * 1000
    max_residual = float(np.max(np.abs(residuals_ms)))

    # --- Drum classification (3-band energy) ---
    # kick: 40-160 Hz, snare: 150-500 Hz + 1-3 kHz, hihat: 6-14 kHz
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)

    S = np.abs(librosa.stft(y))
    freqs = librosa.fft_frequencies(sr=sr)

    def band_energy(f_low, f_high):
        mask = (freqs >= f_low) & (freqs <= f_high)
        return np.sum(S[mask, :], axis=0)

    kick_energy = band_energy(40, 160)
    snare_energy = band_energy(150, 500) + band_energy(1000, 3000)
    hihat_energy = band_energy(6000, 14000)

    beats = []
    for i, t in enumerate(beat_times):
        frame_idx = librosa.time_to_frames(t, sr=sr)
        frame_idx = min(frame_idx, len(kick_energy) - 1)

        k = float(kick_energy[frame_idx])
        s = float(snare_energy[frame_idx])
        h = float(hihat_energy[frame_idx])
        total = k + s + h + 1e-10

        if k / total > 0.5:
            kind = "kick"
        elif s / total > 0.4:
            kind = "snare"
        elif h / total > 0.3:
            kind = "hihat"
        else:
            kind = "kick"  # default for ambiguous

        strength = float(onset_env[min(frame_idx, len(onset_env) - 1)])
        beats.append({
            "t": round(float(t), 6),
            "strength": round(strength, 4),
            "kind": kind,
        })

    # Downbeats (every 4th beat, starting from strongest)
    if len(beats) >= 4:
        first_four = beats[:4]
        downbeat_offset = max(
            range(4), key=lambda i: first_four[i]["strength"]
        )
        downbeats = [
            beats[i]["t"]
            for i in range(downbeat_offset, len(beats), 4)
        ]
    else:
        downbeats = [b["t"] for b in beats]

    return {
        "source": str(Path(audio_path).name),
        "duration_seconds": round(duration, 3),
        "bpm": round(bpm, 3),
        "beat_interval_seconds": round(beat_interval, 6),
        "phase_seconds": round(float(phase), 6),
        "grid_residual_max_ms": round(max_residual, 2),
        "grid_valid": max_residual <= 15.0,
        "beat_count": len(beats),
        "beats": beats,
        "downbeats": [round(d, 6) for d in downbeats],
    }


def beat_frame(beat_data, n, fps=FPS, audio_offset=0.0):
    """Calculate the frame number for beat n.

    beatF(n) = round((phase + audio_offset + n * beat_interval) * fps)

    Args:
        beat_data: dict from analyze()
        n: beat number (0-indexed)
        fps: frame rate (default 30)
        audio_offset: AAC encoder priming offset in seconds (~0.043)
    """
    phase = beat_data["phase_seconds"]
    interval = beat_data["beat_interval_seconds"]
    t = phase + audio_offset + n * interval
    return round(t * fps)


def grid_to_frames(beat_data, fps=FPS, audio_offset=0.0):
    """Convert all beats to frame numbers.

    Returns list of {beat_index, frame, t, kind, strength}.
    """
    result = []
    for i, beat in enumerate(beat_data["beats"]):
        frame = beat_frame(beat_data, i, fps, audio_offset)
        result.append({
            "beat_index": i,
            "frame": frame,
            "t": beat["t"],
            "kind": beat["kind"],
            "strength": beat["strength"],
        })
    return result


def verify(video_path, beat_data, max_error_frames=3, fps=FPS):
    """Verify that cut points in a rendered video align with the beat grid.

    Extracts audio from the video, re-analyzes, and compares beat positions.
    Returns a report dict.
    """
    librosa, _ = _require_librosa()
    import numpy as np

    # Extract audio from video
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "a:0",
            "-show_entries", "stream=sample_rate", "-of", "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(result.stdout)
    sr = int(info["streams"][0]["sample_rate"])

    y, sr = librosa.load(video_path, sr=min(sr, 22050), mono=True)
    _, render_beats = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    render_times = librosa.frames_to_time(render_beats, sr=sr)

    # Compare against design grid
    design_times = np.array([b["t"] for b in beat_data["beats"]])
    errors = []
    for rt in render_times:
        closest_idx = np.argmin(np.abs(design_times - rt))
        error_frames = abs(rt - design_times[closest_idx]) * fps
        errors.append({
            "render_time": round(float(rt), 4),
            "design_time": round(float(design_times[closest_idx]), 4),
            "error_frames": round(float(error_frames), 2),
            "pass": error_frames <= max_error_frames,
        })

    all_pass = all(e["pass"] for e in errors)
    max_err = max(e["error_frames"] for e in errors) if errors else 0

    return {
        "video": str(video_path),
        "max_error_frames": round(max_err, 2),
        "threshold": max_error_frames,
        "pass": all_pass,
        "beat_errors": errors,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def selftest():
    """Smoke test: check librosa + scipy are importable."""
    try:
        _require_librosa()
        print("beat_sync: selftest passed (librosa + scipy found)")
        return 0
    except SystemExit:
        return 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Beat analysis for music-driven video edits."
    )
    parser.add_argument("--selftest", action="store_true")
    commands = parser.add_subparsers(dest="command")

    cmd_analyze = commands.add_parser(
        "analyze", help="Analyze BGM: BPM, beat grid, drum classification"
    )
    cmd_analyze.add_argument("audio", help="Path to BGM audio file")
    cmd_analyze.add_argument("--output", "-o", help="Output JSON path")
    cmd_analyze.add_argument(
        "--sr", type=int, default=22050, help="Sample rate for analysis"
    )

    cmd_grid = commands.add_parser(
        "grid", help="Print beat grid as frame numbers"
    )
    cmd_grid.add_argument(
        "beat_data", help="Path to beat_data.json from analyze"
    )
    cmd_grid.add_argument("--fps", type=int, default=FPS)
    cmd_grid.add_argument(
        "--audio-offset", type=float, default=0.0,
        help="AAC encoder priming offset in seconds",
    )

    cmd_verify = commands.add_parser(
        "verify", help="Verify rendered video beat alignment"
    )
    cmd_verify.add_argument("video", help="Rendered video path")
    cmd_verify.add_argument("beat_data", help="Path to beat_data.json")
    cmd_verify.add_argument(
        "--max-error", type=int, default=3, help="Max allowed frame error"
    )
    cmd_verify.add_argument("--fps", type=int, default=FPS)

    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    if not args.command:
        parser.print_help()
        return 1

    try:
        if args.command == "analyze":
            data = analyze(args.audio, sr=args.sr)
            output = json.dumps(data, ensure_ascii=False, indent=2)
            print(output)
            if args.output:
                Path(args.output).parent.mkdir(parents=True, exist_ok=True)
                Path(args.output).write_text(
                    output + "\n", encoding="utf-8"
                )
                print(f"Wrote {args.output}", file=sys.stderr)
            status = "VALID" if data["grid_valid"] else "DRIFT"
            print(
                f"\n{status}: {data['bpm']:.1f} BPM, "
                f"{data['beat_count']} beats, "
                f"max residual {data['grid_residual_max_ms']:.1f} ms",
                file=sys.stderr,
            )
            return 0

        if args.command == "grid":
            beat_data = json.loads(
                Path(args.beat_data).read_text(encoding="utf-8")
            )
            frames = grid_to_frames(
                beat_data, fps=args.fps, audio_offset=args.audio_offset
            )
            for f in frames:
                kind_sym = {"kick": "K", "snare": "S", "hihat": "H"}.get(
                    f["kind"], "?"
                )
                print(
                    f"beat {f['beat_index']:3d}  frame {f['frame']:5d}  "
                    f"t={f['t']:.3f}s  {kind_sym}  "
                    f"str={f['strength']:.2f}"
                )
            return 0

        if args.command == "verify":
            beat_data = json.loads(
                Path(args.beat_data).read_text(encoding="utf-8")
            )
            report = verify(
                args.video, beat_data,
                max_error_frames=args.max_error, fps=args.fps,
            )
            print(json.dumps(report, indent=2))
            if report["pass"]:
                print(
                    f"\nPASS: max error "
                    f"{report['max_error_frames']:.1f} frames",
                    file=sys.stderr,
                )
            else:
                print(
                    f"\nFAIL: max error "
                    f"{report['max_error_frames']:.1f} frames "
                    f"(threshold: {args.max_error})",
                    file=sys.stderr,
                )
            return 0 if report["pass"] else 1

    except (
        OSError, ValueError, KeyError, subprocess.SubprocessError,
    ) as error:
        print(f"beat_sync: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
