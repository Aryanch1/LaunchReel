"""Command line interface for LaunchReel."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .brief import ASPECTS, THEMES, load_brief, sample_brief
from .pace import review
from .render import captions_srt, render_html
from .storyboard import format_time, plan, shot_list


def build(brief_path: str, out_dir: str) -> dict:
    brief = load_brief(brief_path)
    scenes = plan(brief)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "film": out / "film.html",
        "shot_list": out / "shot_list.md",
        "captions": out / "captions.srt",
        "edit_map": out / "edit_map.json",
        "pace": out / "pace.json",
    }
    files["film"].write_text(render_html(brief, scenes), encoding="utf-8")
    files["shot_list"].write_text(shot_list(brief, scenes), encoding="utf-8")
    files["captions"].write_text(captions_srt(scenes), encoding="utf-8")
    files["edit_map"].write_text(
        json.dumps(
            {
                "product": brief.product,
                "duration": brief.duration,
                "size": list(brief.size),
                "theme": brief.theme,
                "scenes": [s.to_dict() for s in scenes],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    pace = review(scenes)
    files["pace"].write_text(json.dumps(pace, indent=2) + "\n", encoding="utf-8")
    return {"brief": brief, "scenes": scenes, "files": files, "pace": pace}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="launchreel", description="Launch films from a brief, rendered as editable code.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Write a sample brief you can edit")
    p_init.add_argument("path", nargs="?", default="brief.json")

    p_validate = sub.add_parser("validate", help="Check a brief without building")
    p_validate.add_argument("brief")

    p_plan = sub.add_parser("plan", help="Print the timed storyboard")
    p_plan.add_argument("brief")

    p_build = sub.add_parser("build", help="Build film.html, shot list, captions and edit map")
    p_build.add_argument("brief")
    p_build.add_argument("--out", default="out")

    sub.add_parser("themes", help="List themes and aspect ratios")

    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            Path(args.path).write_text(json.dumps(sample_brief(), indent=2) + "\n", encoding="utf-8")
            print(f"Wrote sample brief to {args.path}")
        elif args.command == "validate":
            brief = load_brief(args.brief)
            print(f"Brief for {brief.product} is valid: {len(brief.features)} features, {brief.duration:g} seconds, theme {brief.theme}.")
        elif args.command == "plan":
            brief = load_brief(args.brief)
            for scene in plan(brief):
                print(f"{scene.index}. {format_time(scene.start)} to {format_time(scene.end)}  {scene.kind}: {scene.headline}")
        elif args.command == "build":
            result = build(args.brief, args.out)
            for name, path in result["files"].items():
                print(f"{name}: {path}")
            pace = result["pace"]
            if pace["notes"]:
                print("Pace notes:")
                for note in pace["notes"]:
                    print(f"  {note}")
            else:
                print("Pace check passed. Every caption can be read in time.")
        elif args.command == "themes":
            print("Themes: " + ", ".join(sorted(THEMES)))
            for name, (w, h) in ASPECTS.items():
                print(f"{name}: {w} by {h}")
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
