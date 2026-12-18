# LaunchReel

Launch films from a brief, rendered as editable code.

By Aryanmouli Cherupalli.

You write one small brief about your product. LaunchReel directs the cut. It plans a timed storyboard, renders a self contained animated film you can open in any browser, writes the captions, and checks whether a viewer can actually read each scene before it cuts away. You get the film and the code to change it.

## Why this exists

A launch film usually dies in a timeline editor. One word changes and the whole export starts again. LaunchReel keeps the film as plain code and plain text. Change a feature line in the brief, rebuild, and the new cut is ready in a second. The storyboard, the captions and the edit map all stay in sync because they all come from the same brief.

## What you get from one build

| Output | What it is |
| --- | --- |
| film.html | The animated launch film. One file, no dependencies, play and pause and restart built in |
| shot_list.md | Every scene with its time window, headline and motion, plus direction notes |
| captions.srt | Timed captions ready for any video platform |
| edit_map.json | The full scene map as data, so other tools can read the cut |
| pace.json | A reading pace review that flags captions a viewer cannot finish in time |

## Quick start

```bash
python3 -m launchreel init brief.json
python3 -m launchreel validate brief.json
python3 -m launchreel plan brief.json
python3 -m launchreel build brief.json --out out
```

Then open `out/film.html` in a browser and press Play. Press the space bar to pause. Record the stage with any screen recorder when you want a video file, or share the page itself.

A ready made brief lives in `examples/sample_brief.json`.

## Writing a good brief

```json
{
  "product": "NotePilot",
  "tagline": "Meetings that write their own follow ups",
  "problem": "Decisions vanish the moment the call ends.",
  "features": [
    "Live notes that stay on your machine",
    "Action items with owners and dates",
    "One click summary for the whole team"
  ],
  "proof": "Set up in two minutes. No bot joins your call.",
  "call_to_action": "Start your first meeting with NotePilot.",
  "duration": 30,
  "theme": "cobalt",
  "aspect": "landscape",
  "captions": true
}
```

Only `product`, `tagline` and `features` are required. Everything else has a sensible default. Keep each feature to one short line. One idea per frame is the whole discipline.

## How the cut is directed

Every film follows the same honest arc. The hook opens on the product name and tagline. The problem names the pain in one line. Each feature gets its own scene and its own cut. The proof scene says why it lands. The closing returns to the product name with one clear invitation.

Scene lengths are weighted, not equal. The hook and the closing breathe. Features share the middle. The final scene always ends exactly on your chosen duration, so a thirty second brief produces a thirty second film with no gaps and no overlap.

Motion rotates through three moves. Rise lifts the headline into frame. Slide brings it in from the side. Zoom settles it from slightly small to full size. The rotation keeps a short film feeling alive without turning it into a circus.

## Themes and shapes

Run `python3 -m launchreel themes` to list them.

Themes: cobalt, coral, forest, sunset and mono. Each one sets the stage background, the ink, the accent and the soft glow behind the headline.

Shapes: landscape at 1920 by 1080, portrait at 1080 by 1350, square at 1080 by 1080, and vertical at 1080 by 1920. Pick portrait or vertical when the film is headed for a phone feed.

## The pace check

Captions fail quietly. A line that looks fine in a document can be unreadable in two seconds on screen. LaunchReel measures every caption against a calm reading speed and flags any scene that cuts away before a viewer could finish the line. The fix is always one of two moves. Shorten the caption, or give the film more seconds. The pace report tells you exactly which scene needs the work.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT. Copyright (c) Aryanmouli Cherupalli. See the LICENSE file.
