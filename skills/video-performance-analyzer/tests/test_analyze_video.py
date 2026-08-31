import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT_PATH = Path(__file__).parents[1] / "scripts" / "analyze_video.py"
SPEC = importlib.util.spec_from_file_location("analyze_video", SCRIPT_PATH)
analyze_video = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(analyze_video)


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        return json.dumps(self.data).encode("utf-8")


class AtlasProviderTests(unittest.TestCase):
    def test_local_video_is_encoded_as_a_data_url(self):
        with tempfile.NamedTemporaryFile(suffix=".mp4") as video:
            video.write(b"video-bytes")
            video.flush()

            result = analyze_video.atlas_video_url(video.name)

        self.assertTrue(result.startswith("data:video/mp4;base64,"))

    def test_youtube_pages_are_rejected_for_atlas(self):
        with self.assertRaisesRegex(ValueError, "direct video URL"):
            analyze_video.atlas_video_url("https://www.youtube.com/watch?v=demo")

    def test_atlas_analysis_uses_openai_compatible_video_content(self):
        captured = {}

        def fake_urlopen(request, timeout):
            captured["request"] = request
            captured["timeout"] = timeout
            return FakeResponse({"choices": [{"message": {"content": "analysis"}}]})

        with patch.dict(os.environ, {"ATLASCLOUD_API_KEY": "test-key"}, clear=False):
            with patch.object(analyze_video.urllib.request, "urlopen", side_effect=fake_urlopen):
                result = analyze_video.run_atlas_analysis("https://example.com/video.mp4")

        payload = json.loads(captured["request"].data)
        content = payload["messages"][0]["content"]
        self.assertEqual(result, "analysis")
        self.assertEqual(payload["model"], "qwen/qwen3.5-397b-a17b")
        self.assertEqual(content[0]["type"], "video_url")
        self.assertEqual(content[0]["video_url"]["url"], "https://example.com/video.mp4")
        self.assertEqual(captured["timeout"], 300)


if __name__ == "__main__":
    unittest.main()
