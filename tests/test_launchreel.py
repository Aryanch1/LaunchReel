import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from launchreel import Brief, brief_from_dict, captions_srt, plan, render_html, review, sample_brief, shot_list
from launchreel.cli import build, main


def make(**overrides):
    data = sample_brief()
    data.update(overrides)
    return brief_from_dict(data)


class BriefTests(unittest.TestCase):
    def test_sample_brief_is_valid(self):
        self.assertEqual(make().validate(), [])

    def test_missing_product_fails(self):
        self.assertIn("product is required", make(product="").validate())

    def test_no_features_fails(self):
        self.assertTrue(any("feature" in e for e in make(features=[]).validate()))

    def test_too_many_features_fails(self):
        self.assertTrue(make(features=["a"] * 7).validate())

    def test_duration_bounds(self):
        self.assertTrue(make(duration=3).validate())
        self.assertTrue(make(duration=300).validate())
        self.assertEqual(make(duration=60).validate(), [])

    def test_unknown_theme_and_aspect_fail(self):
        self.assertTrue(make(theme="neon").validate())
        self.assertTrue(make(aspect="wide").validate())

    def test_unknown_field_rejected(self):
        with self.assertRaises(ValueError):
            brief_from_dict({"product": "X", "tagline": "Y", "features": ["f"], "bogus": 1})

    def test_defaults_fill_in(self):
        brief = Brief(product="Solo", tagline="Ships fast", features=["One thing"])
        self.assertIn("Solo", brief.resolved_cta())
        self.assertTrue(brief.resolved_problem())
        self.assertTrue(brief.resolved_proof())

    def test_size_and_palette(self):
        brief = make(aspect="portrait", theme="coral")
        self.assertEqual(brief.size, (1080, 1350))
        self.assertIn("accent", brief.palette)


class StoryboardTests(unittest.TestCase):
    def test_scene_count(self):
        self.assertEqual(len(plan(make())), 7)  # hook, problem, 3 features, proof, closing

    def test_scenes_cover_full_duration_without_gaps(self):
        scenes = plan(make(duration=45))
        self.assertEqual(scenes[0].start, 0)
        self.assertEqual(scenes[-1].end, 45)
        for earlier, later in zip(scenes, scenes[1:]):
            self.assertEqual(earlier.end, later.start)

    def test_hook_and_closing_carry_product(self):
        scenes = plan(make())
        self.assertEqual(scenes[0].headline, "NotePilot")
        self.assertEqual(scenes[-1].headline, "NotePilot")

    def test_single_feature_still_plans(self):
        self.assertEqual(len(plan(make(features=["Only one"]))), 5)

    def test_shot_list_mentions_every_scene(self):
        brief = make()
        text = shot_list(brief, plan(brief))
        self.assertIn("NotePilot", text)
        self.assertIn("closing", text)


class RenderTests(unittest.TestCase):
    def test_html_contains_product_and_controls(self):
        brief = make()
        page = render_html(brief, plan(brief))
        self.assertIn("NotePilot", page)
        self.assertIn('id="play"', page)
        self.assertIn("aspect-ratio: 1920 / 1080", page)

    def test_html_escapes_markup(self):
        brief = make(product="<script>alert(1)</script>")
        page = render_html(brief, plan(brief))
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_captions_can_be_hidden(self):
        brief = make(captions=False)
        page = render_html(brief, plan(brief))
        self.assertNotIn("Decisions vanish", page.split("<script>")[0])

    def test_srt_shape(self):
        srt = captions_srt(plan(make()))
        self.assertIn("00:00:00,000 -->", srt)
        self.assertIn("NotePilot", srt)


class PaceTests(unittest.TestCase):
    def test_sample_pace_passes(self):
        result = review(plan(make()))
        self.assertEqual(result["total_seconds"], 30)
        self.assertTrue(result["ok"], result["notes"])

    def test_crowded_caption_is_flagged(self):
        brief = make(duration=6, features=[" ".join(["word"] * 60)])
        result = review(plan(brief))
        self.assertFalse(result["ok"])
        self.assertTrue(result["notes"])


class CliTests(unittest.TestCase):
    def test_build_writes_every_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            brief_path = Path(tmp) / "brief.json"
            brief_path.write_text(json.dumps(sample_brief()), encoding="utf-8")
            result = build(str(brief_path), str(Path(tmp) / "out"))
            for path in result["files"].values():
                self.assertTrue(path.exists(), path)
            edit_map = json.loads(result["files"]["edit_map"].read_text())
            self.assertEqual(len(edit_map["scenes"]), 7)

    def test_main_init_validate_plan_themes(self):
        with tempfile.TemporaryDirectory() as tmp:
            brief_path = str(Path(tmp) / "brief.json")
            self.assertEqual(main(["init", brief_path]), 0)
            self.assertEqual(main(["validate", brief_path]), 0)
            self.assertEqual(main(["plan", brief_path]), 0)
        self.assertEqual(main(["themes"]), 0)

    def test_main_bad_brief_returns_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"product": ""}), encoding="utf-8")
            self.assertEqual(main(["validate", str(bad)]), 1)


if __name__ == "__main__":
    unittest.main()
