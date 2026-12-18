"""LaunchReel. Launch films from a brief, rendered as editable code.

Copyright (c) Aryanmouli Cherupalli. MIT License.
"""

from .brief import ASPECTS, THEMES, Brief, brief_from_dict, load_brief, sample_brief
from .pace import review
from .render import captions_srt, render_html
from .storyboard import Scene, plan, shot_list

__version__ = "1.0.0"
__all__ = [
    "ASPECTS",
    "THEMES",
    "Brief",
    "Scene",
    "brief_from_dict",
    "captions_srt",
    "load_brief",
    "plan",
    "render_html",
    "review",
    "sample_brief",
    "shot_list",
]
