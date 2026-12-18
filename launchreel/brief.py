"""Brief loading and validation for LaunchReel."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

THEMES = {
    "cobalt": {"bg": "#0b1026", "ink": "#f4f6ff", "accent": "#4f7cff", "soft": "#1b2450"},
    "coral": {"bg": "#1d0f12", "ink": "#fff3ef", "accent": "#ff6b57", "soft": "#3a1c22"},
    "forest": {"bg": "#0c1a14", "ink": "#eefaf2", "accent": "#35c48d", "soft": "#173529"},
    "sunset": {"bg": "#1c1026", "ink": "#fff6ec", "accent": "#ffb347", "soft": "#38204d"},
    "mono": {"bg": "#111111", "ink": "#f5f5f5", "accent": "#ffffff", "soft": "#2a2a2a"},
}

ASPECTS = {
    "landscape": (1920, 1080),
    "portrait": (1080, 1350),
    "square": (1080, 1080),
    "vertical": (1080, 1920),
}


@dataclass
class Brief:
    product: str
    tagline: str
    features: list[str]
    duration: float = 30.0
    theme: str = "cobalt"
    aspect: str = "landscape"
    problem: str = ""
    proof: str = ""
    call_to_action: str = ""
    audience: str = ""
    captions: bool = True

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.product.strip():
            errors.append("product is required")
        if not self.tagline.strip():
            errors.append("tagline is required")
        if not self.features:
            errors.append("at least one feature is required")
        if len(self.features) > 6:
            errors.append("at most six features fit one launch film")
        if any(not f.strip() for f in self.features):
            errors.append("features must not be blank")
        if not 6 <= self.duration <= 120:
            errors.append("duration must be between 6 and 120 seconds")
        if self.theme not in THEMES:
            errors.append(f"theme must be one of {', '.join(sorted(THEMES))}")
        if self.aspect not in ASPECTS:
            errors.append(f"aspect must be one of {', '.join(sorted(ASPECTS))}")
        return errors

    @property
    def size(self) -> tuple[int, int]:
        return ASPECTS[self.aspect]

    @property
    def palette(self) -> dict[str, str]:
        return THEMES[self.theme]

    def resolved_problem(self) -> str:
        return self.problem.strip() or "The old way is slow, scattered and easy to forget."

    def resolved_proof(self) -> str:
        return self.proof.strip() or "Built for real work, ready on day one."

    def resolved_cta(self) -> str:
        return self.call_to_action.strip() or f"Try {self.product} today."


def brief_from_dict(data: dict) -> Brief:
    if not isinstance(data, dict):
        raise ValueError("brief must be a JSON object")
    known = {f for f in Brief.__dataclass_fields__}
    unknown = sorted(set(data) - known)
    if unknown:
        raise ValueError(f"unknown brief fields: {', '.join(unknown)}")
    features = data.get("features", [])
    if isinstance(features, str):
        features = [features]
    return Brief(
        product=str(data.get("product", "")),
        tagline=str(data.get("tagline", "")),
        features=[str(f) for f in features],
        duration=float(data.get("duration", 30.0)),
        theme=str(data.get("theme", "cobalt")).lower(),
        aspect=str(data.get("aspect", "landscape")).lower(),
        problem=str(data.get("problem", "")),
        proof=str(data.get("proof", "")),
        call_to_action=str(data.get("call_to_action", "")),
        audience=str(data.get("audience", "")),
        captions=bool(data.get("captions", True)),
    )


def load_brief(path: str | Path) -> Brief:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    brief = brief_from_dict(data)
    errors = brief.validate()
    if errors:
        raise ValueError("; ".join(errors))
    return brief


def sample_brief() -> dict:
    return {
        "product": "NotePilot",
        "tagline": "Meetings that write their own follow ups",
        "problem": "Decisions vanish the moment the call ends.",
        "features": [
            "Live notes that stay on your machine",
            "Action items with owners and dates",
            "One click summary for the whole team",
        ],
        "proof": "Set up in two minutes. No bot joins your call.",
        "call_to_action": "Start your first meeting with NotePilot.",
        "audience": "busy product teams",
        "duration": 30,
        "theme": "cobalt",
        "aspect": "landscape",
        "captions": True,
    }
