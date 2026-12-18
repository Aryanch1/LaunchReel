"""Turn a brief into a timed storyboard."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .brief import Brief

MOTIONS = ["rise", "slide", "zoom", "rise", "slide", "zoom", "rise", "slide", "zoom"]


@dataclass
class Scene:
    index: int
    kind: str
    headline: str
    caption: str
    start: float
    end: float
    motion: str

    @property
    def seconds(self) -> float:
        return round(self.end - self.start, 3)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["seconds"] = self.seconds
        return data


def _weights(brief: Brief) -> list[tuple[str, str, str, float]]:
    rows: list[tuple[str, str, str, float]] = [
        ("hook", brief.product, brief.tagline, 0.16),
        ("problem", "The problem", brief.resolved_problem(), 0.15),
    ]
    share = 0.41 / len(brief.features)
    for i, feature in enumerate(brief.features, start=1):
        rows.append((f"feature {i}", feature, feature, share))
    rows.append(("proof", "Why it lands", brief.resolved_proof(), 0.14))
    rows.append(("closing", brief.product, brief.resolved_cta(), 0.14))
    return rows


def plan(brief: Brief) -> list[Scene]:
    errors = brief.validate()
    if errors:
        raise ValueError("; ".join(errors))
    rows = _weights(brief)
    scenes: list[Scene] = []
    cursor = 0.0
    for i, (kind, headline, caption, weight) in enumerate(rows):
        if i == len(rows) - 1:
            end = float(brief.duration)
        else:
            end = round(cursor + brief.duration * weight, 2)
        scenes.append(
            Scene(
                index=i + 1,
                kind=kind,
                headline=headline.strip(),
                caption=caption.strip(),
                start=round(cursor, 2),
                end=round(end, 2),
                motion=MOTIONS[i % len(MOTIONS)],
            )
        )
        cursor = end
    return scenes


def format_time(seconds: float) -> str:
    minutes = int(seconds // 60)
    rest = seconds - minutes * 60
    return f"{minutes:02d}:{rest:05.2f}"


def shot_list(brief: Brief, scenes: list[Scene]) -> str:
    lines = [
        f"# Shot list for {brief.product}",
        "",
        f"Tagline: {brief.tagline}",
        f"Runtime: {brief.duration:g} seconds at {brief.size[0]} by {brief.size[1]}",
        f"Theme: {brief.theme}",
        "",
        "| Scene | Time | Kind | Headline | Motion |",
        "| --- | --- | --- | --- | --- |",
    ]
    for scene in scenes:
        lines.append(
            f"| {scene.index} | {format_time(scene.start)} to {format_time(scene.end)} "
            f"| {scene.kind} | {scene.headline} | {scene.motion} |"
        )
    lines.append("")
    lines.append("Direction notes")
    lines.append("")
    lines.append("Hold the hook still for a beat before the first move.")
    lines.append("Let each feature land on its own cut. Never stack two ideas in one frame.")
    lines.append("End on the product name and the invitation. Nothing else competes with it.")
    lines.append("")
    return "\n".join(lines)
