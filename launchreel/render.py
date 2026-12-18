"""Render the film as one self contained HTML file, plus captions."""

from __future__ import annotations

import html
import json

from .brief import Brief
from .storyboard import Scene


def _srt_time(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    if millis == 1000:
        secs += 1
        millis = 0
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def captions_srt(scenes: list[Scene]) -> str:
    blocks = []
    for scene in scenes:
        blocks.append(
            f"{scene.index}\n{_srt_time(scene.start)} --> {_srt_time(scene.end)}\n{scene.caption}\n"
        )
    return "\n".join(blocks)


def render_html(brief: Brief, scenes: list[Scene]) -> str:
    palette = brief.palette
    width, height = brief.size
    scene_markup = []
    for scene in scenes:
        scene_markup.append(
            '<section class="scene motion-{motion}" data-start="{start}" data-end="{end}">'
            '<p class="kind">{kind}</p><h1>{headline}</h1>'
            '<p class="caption">{caption}</p></section>'.format(
                motion=html.escape(scene.motion),
                start=scene.start,
                end=scene.end,
                kind=html.escape(scene.kind),
                headline=html.escape(scene.headline),
                caption=html.escape(scene.caption) if brief.captions else "",
            )
        )
    data = json.dumps([s.to_dict() for s in scenes]).replace("<", "\\u003c")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(brief.product)} launch film</title>
<style>
  :root {{ --bg: {palette['bg']}; --ink: {palette['ink']}; --accent: {palette['accent']}; --soft: {palette['soft']}; }}
  * {{ box-sizing: border-box; margin: 0; }}
  body {{ background: #050505; color: var(--ink); font-family: Georgia, 'Times New Roman', serif;
         min-height: 100vh; display: grid; place-items: center; padding: 24px; }}
  .stage {{ position: relative; width: min(96vw, {width}px); aspect-ratio: {width} / {height};
            background: radial-gradient(circle at 78% 18%, var(--soft), var(--bg) 62%);
            overflow: hidden; border-radius: 18px; box-shadow: 0 30px 80px rgba(0,0,0,.55); }}
  .scene {{ position: absolute; inset: 0; display: flex; flex-direction: column;
            align-items: center; justify-content: center; text-align: center;
            padding: 8%; opacity: 0; pointer-events: none; transition: opacity .45s ease; }}
  .scene.live {{ opacity: 1; }}
  .scene.live h1 {{ animation: var(--move) .9s cubic-bezier(.2,.8,.2,1) both; }}
  .motion-rise {{ --move: rise; }} .motion-slide {{ --move: slide; }} .motion-zoom {{ --move: zoom; }}
  @keyframes rise {{ from {{ transform: translateY(46px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}
  @keyframes slide {{ from {{ transform: translateX(-64px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}
  @keyframes zoom {{ from {{ transform: scale(.86); opacity: 0; }} to {{ transform: scale(1); opacity: 1; }} }}
  .kind {{ letter-spacing: .34em; text-transform: uppercase; font-family: Arial, sans-serif;
           font-size: clamp(11px, 1.4vw, 16px); color: var(--accent); margin-bottom: 22px; }}
  h1 {{ font-size: clamp(34px, 6.4vw, 84px); line-height: 1.04; font-weight: 600; max-width: 14ch; }}
  .caption {{ margin-top: 26px; font-family: Arial, sans-serif; font-size: clamp(15px, 2vw, 24px);
              line-height: 1.45; max-width: 42ch; opacity: .92; }}
  .bar {{ position: absolute; left: 0; bottom: 0; height: 6px; background: var(--accent); width: 0; }}
  .controls {{ display: flex; gap: 12px; justify-content: center; margin-top: 18px; }}
  button {{ font-family: Arial, sans-serif; font-size: 15px; padding: 10px 22px; border-radius: 999px;
            border: 1px solid #444; background: #161616; color: #f5f5f5; cursor: pointer; }}
  button:hover {{ border-color: var(--accent); }}
</style>
</head>
<body>
<main>
  <div class="stage" id="stage">
    {''.join(scene_markup)}
    <div class="bar" id="bar"></div>
  </div>
  <div class="controls">
    <button id="play" type="button">Play</button>
    <button id="restart" type="button">Restart</button>
  </div>
</main>
<script>
const scenes = {data};
const total = {brief.duration};
const nodes = [...document.querySelectorAll('.scene')];
const bar = document.getElementById('bar');
const playBtn = document.getElementById('play');
let startedAt = null, elapsed = 0, playing = false, raf = null;
function draw(t) {{
  nodes.forEach((node, i) => node.classList.toggle('live', t >= scenes[i].start && t < scenes[i].end));
  if (t >= total) nodes[nodes.length - 1].classList.add('live');
  bar.style.width = Math.min(100, t / total * 100) + '%';
}}
function tick(now) {{
  if (!playing) return;
  elapsed = (now - startedAt) / 1000;
  if (elapsed >= total) {{ elapsed = total; pause(); }}
  draw(elapsed);
  if (playing) raf = requestAnimationFrame(tick);
}}
function play() {{
  if (elapsed >= total) elapsed = 0;
  playing = true; playBtn.textContent = 'Pause';
  startedAt = performance.now() - elapsed * 1000;
  raf = requestAnimationFrame(tick);
}}
function pause() {{ playing = false; playBtn.textContent = 'Play'; cancelAnimationFrame(raf); }}
playBtn.addEventListener('click', () => playing ? pause() : play());
document.getElementById('restart').addEventListener('click', () => {{ elapsed = 0; draw(0); play(); }});
document.addEventListener('keydown', (e) => {{ if (e.code === 'Space') {{ e.preventDefault(); playing ? pause() : play(); }} }});
draw(0);
</script>
</body>
</html>
"""
