#!/usr/bin/env python3
"""Python bridge to Remotion for video-shotcraft renders.

Calls npx remotion render/still from the DTC Engine's Python pipeline,
so Remotion compositions can be used alongside the existing ffmpeg workflow.

Usage:
  shotcraft_render.py render --composition BrandPromo --props p.json -o out.mp4
  shotcraft_render.py still --composition BrandPromo --props p.json -o out.png
  shotcraft_render.py shot --card spotlight-hero-card --props p.json -o out.mov --transparent
  shotcraft_render.py check
  shotcraft_render.py --selftest
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "video-shotcraft"
TEMPLATE = VENDOR / "template"
FPS = 30


def _node_bin():
    """Find node binary."""
    custom = os.environ.get("NODE_BIN")
    if custom and shutil.which(custom):
        return custom
    if shutil.which("node"):
        return "node"
    raise FileNotFoundError(
        "Node.js not found. Install Node.js >= 18 or set NODE_BIN env var."
    )


def _npx():
    """Find npx binary."""
    if shutil.which("npx"):
        return "npx"
    raise FileNotFoundError("npx not found. Install Node.js >= 18.")


def _check_vendor():
    """Check that video-shotcraft is cloned into vendor/."""
    if not VENDOR.is_dir():
        raise FileNotFoundError(
            f"video-shotcraft not found at {VENDOR}.\n"
            "Run: git clone https://github.com/Vincentwei1021/"
            "video-shotcraft.git vendor/video-shotcraft"
        )
    if not (TEMPLATE / "node_modules").is_dir():
        raise FileNotFoundError(
            "Remotion dependencies not installed.\n"
            f"Run: cd {TEMPLATE} && npm install"
        )


def _run_remotion(args, cwd, timeout=300):
    """Run a Remotion command and return the result."""
    cmd = [_npx()] + args
    print(f"shotcraft: {' '.join(cmd)}", file=sys.stderr)
    result = subprocess.run(
        cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout
    )
    if result.returncode != 0:
        lines = result.stderr.strip().splitlines()
        for line in lines[-20:]:
            print(f"  remotion: {line}", file=sys.stderr)
        raise subprocess.CalledProcessError(result.returncode, cmd)
    return result


def _extra_flags():
    """Return concurrency and chrome flags."""
    flags = []
    try:
        cores = os.cpu_count() or 2
        if cores <= 2:
            flags.append("--concurrency=1")
    except Exception:
        pass
    chrome = os.environ.get("REMOTION_CHROME_PATH")
    if chrome:
        flags.append(f"--browser-executable={chrome}")
    return flags


def render(project, composition, props_path, output, fps=FPS, extra_args=None):
    """Render a full Remotion composition to MP4.

    Args:
        project: Path to the Remotion project directory
        composition: Composition ID to render
        props_path: Path to JSON file with input props
        output: Output file path (.mp4)
        fps: Frame rate (default 30)
        extra_args: Additional Remotion CLI args
    """
    _check_vendor()
    project = Path(project)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    args = [
        "remotion", "render",
        "src/index.ts", composition,
        str(output.resolve()),
        f"--props={Path(props_path).resolve()}",
        f"--fps={fps}",
        "--codec=h264",
        "--crf=18",
    ]
    args += _extra_flags()
    if extra_args:
        args += extra_args

    _run_remotion(args, cwd=project, timeout=600)
    if not output.exists():
        raise FileNotFoundError(f"Render did not produce output: {output}")
    size_mb = output.stat().st_size / (1024 * 1024)
    print(
        f"shotcraft: rendered {output} ({size_mb:.1f} MB)", file=sys.stderr
    )
    return str(output)


def still(project, composition, props_path, output, frame=0):
    """Render a single frame to PNG.

    Args:
        project: Path to the Remotion project directory
        composition: Composition ID
        props_path: Path to JSON file with input props
        output: Output file path (.png)
        frame: Frame number to render
    """
    _check_vendor()
    project = Path(project)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    args = [
        "remotion", "still",
        "src/index.ts", composition,
        str(output.resolve()),
        f"--props={Path(props_path).resolve()}",
        f"--frame={frame}",
    ]
    args += _extra_flags()

    _run_remotion(args, cwd=project, timeout=120)
    if not output.exists():
        raise FileNotFoundError(
            f"Still render did not produce output: {output}"
        )
    print(
        f"shotcraft: rendered still frame {frame} -> {output}",
        file=sys.stderr,
    )
    return str(output)


def render_shot(card_name, props_path, output, transparent=False, fps=FPS):
    """Render a single shot card to a video clip.

    If transparent=True, renders to ProRes 4444 with alpha channel,
    suitable for overlay in render_batch.py's ffmpeg pipeline.

    Args:
        card_name: Shot card name (e.g., 'spotlight-hero-card')
        props_path: Path to JSON props for the shot
        output: Output file path (.mov for transparent, .mp4 otherwise)
        transparent: Whether to render with alpha channel
        fps: Frame rate
    """
    _check_vendor()
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    # Look for the shot's demo composition
    demos_dir = VENDOR / "demos"
    card_dir = None
    for category_dir in sorted(demos_dir.iterdir()):
        if not category_dir.is_dir() or category_dir.name.startswith("_"):
            continue
        candidate = category_dir / card_name
        if candidate.is_dir():
            card_dir = candidate
            break

    if card_dir is None:
        raise FileNotFoundError(
            f"Shot card '{card_name}' not found in {demos_dir}.\n"
            "Browse cards at: https://vincentwei1021.github.io/"
            "video-shotcraft/library.html"
        )

    args = [
        "remotion", "render",
        "src/index.ts", card_name,
        str(output.resolve()),
        f"--props={Path(props_path).resolve()}",
        f"--fps={fps}",
    ]

    if transparent:
        args += ["--codec=prores", "--prores-profile=4444"]
    else:
        args += ["--codec=h264", "--crf=18"]

    args += _extra_flags()

    _run_remotion(args, cwd=TEMPLATE, timeout=300)
    if not output.exists():
        raise FileNotFoundError(
            f"Shot render did not produce output: {output}"
        )
    size_mb = output.stat().st_size / (1024 * 1024)
    print(
        f"shotcraft: rendered shot '{card_name}' -> {output} "
        f"({size_mb:.1f} MB)",
        file=sys.stderr,
    )
    return str(output)


def check():
    """Check that all prerequisites are met."""
    issues = []

    # Node.js
    try:
        node = _node_bin()
        result = subprocess.run(
            [node, "--version"], capture_output=True, text=True
        )
        version = result.stdout.strip()
        major = int(version.lstrip("v").split(".")[0])
        if major < 18:
            issues.append(f"Node.js {version} is too old (need >= 18)")
        else:
            print(f"  Node.js: {version} OK")
    except (FileNotFoundError, ValueError) as e:
        issues.append(f"Node.js: {e}")

    # npx
    try:
        _npx()
        print("  npx: found")
    except FileNotFoundError as e:
        issues.append(f"npx: {e}")

    # ffmpeg
    if shutil.which("ffmpeg"):
        print("  ffmpeg: found")
    else:
        issues.append("ffmpeg not found")

    # vendor/video-shotcraft
    if VENDOR.is_dir():
        print(f"  vendor: {VENDOR} exists")
        if (TEMPLATE / "node_modules").is_dir():
            print("  template: node_modules installed")
        else:
            issues.append(f"Run: cd {TEMPLATE} && npm install")
    else:
        issues.append(
            "Clone: git clone https://github.com/Vincentwei1021/"
            "video-shotcraft.git vendor/video-shotcraft"
        )

    # librosa (optional)
    try:
        import librosa
        print("  librosa: installed (beat sync available)")
    except ImportError:
        print(
            "  librosa: not installed (beat sync unavailable; "
            "pip install librosa scipy)"
        )

    if issues:
        print(f"\n{len(issues)} issue(s):")
        for issue in issues:
            print(f"  - {issue}")
        return 1
    else:
        print("\nAll checks passed.")
        return 0


def selftest():
    """Quick smoke test."""
    try:
        _node_bin()
        print("shotcraft_render: node found")
    except FileNotFoundError:
        print("shotcraft_render: node NOT found (install Node.js >= 18)")
        return 1
    if VENDOR.is_dir():
        print(f"shotcraft_render: vendor dir exists at {VENDOR}")
    else:
        print("shotcraft_render: vendor dir missing (run: git clone ...)")
    print("shotcraft_render: selftest done")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Python bridge to Remotion for video-shotcraft renders."
    )
    parser.add_argument("--selftest", action="store_true")
    commands = parser.add_subparsers(dest="command")

    cmd_render = commands.add_parser(
        "render", help="Render a full composition to MP4"
    )
    cmd_render.add_argument(
        "--project", default=str(TEMPLATE), help="Remotion project dir"
    )
    cmd_render.add_argument(
        "--composition", required=True, help="Composition ID"
    )
    cmd_render.add_argument("--props", required=True, help="Props JSON file")
    cmd_render.add_argument(
        "--output", "-o", required=True, help="Output path (.mp4)"
    )
    cmd_render.add_argument("--fps", type=int, default=FPS)

    cmd_still = commands.add_parser(
        "still", help="Render a single frame to PNG"
    )
    cmd_still.add_argument(
        "--project", default=str(TEMPLATE), help="Remotion project dir"
    )
    cmd_still.add_argument(
        "--composition", required=True, help="Composition ID"
    )
    cmd_still.add_argument("--props", required=True, help="Props JSON file")
    cmd_still.add_argument(
        "--output", "-o", required=True, help="Output path (.png)"
    )
    cmd_still.add_argument("--frame", type=int, default=0, help="Frame number")

    cmd_shot = commands.add_parser("shot", help="Render a single shot card")
    cmd_shot.add_argument("--card", required=True, help="Shot card name")
    cmd_shot.add_argument("--props", required=True, help="Props JSON file")
    cmd_shot.add_argument(
        "--output", "-o", required=True, help="Output path"
    )
    cmd_shot.add_argument(
        "--transparent", action="store_true",
        help="Render with alpha (ProRes 4444)",
    )
    cmd_shot.add_argument("--fps", type=int, default=FPS)

    commands.add_parser("check", help="Check all prerequisites")

    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    if not args.command:
        parser.print_help()
        return 1

    try:
        if args.command == "render":
            render(
                args.project, args.composition, args.props,
                args.output, fps=args.fps,
            )
            return 0
        if args.command == "still":
            still(
                args.project, args.composition, args.props,
                args.output, frame=args.frame,
            )
            return 0
        if args.command == "shot":
            render_shot(
                args.card, args.props, args.output,
                transparent=args.transparent, fps=args.fps,
            )
            return 0
        if args.command == "check":
            return check()
    except (
        FileNotFoundError, subprocess.CalledProcessError,
        subprocess.TimeoutExpired,
    ) as error:
        print(f"shotcraft_render: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
