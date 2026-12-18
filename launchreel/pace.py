"""Pace review: can a viewer actually read each scene in time?"""

from __future__ import annotations

from .storyboard import Scene

READING_WPM = 150


def review(scenes: list[Scene]) -> dict:
    notes: list[str] = []
    rows = []
    for scene in scenes:
        words = len(scene.caption.split())
        needed = words / READING_WPM * 60 if words else 0.0
        ok = scene.seconds >= needed
        if not ok:
            notes.append(
                f"Scene {scene.index} ({scene.kind}) needs {needed:.1f}s to read "
                f"but only gets {scene.seconds:.1f}s. Shorten the caption or lengthen the film."
            )
        if scene.seconds < 1.2:
            notes.append(f"Scene {scene.index} ({scene.kind}) flashes by in {scene.seconds:.1f}s.")
        rows.append(
            {
                "scene": scene.index,
                "kind": scene.kind,
                "seconds": scene.seconds,
                "words": words,
                "reading_seconds": round(needed, 2),
                "ok": ok,
            }
        )
    total = round(sum(s.seconds for s in scenes), 2)
    return {"total_seconds": total, "scenes": rows, "notes": notes, "ok": not notes}
