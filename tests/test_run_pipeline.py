import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from run_pipeline import build_output_bundle, detect_input_kind  # noqa: E402


class RunPipelineTests(unittest.TestCase):
    def test_detects_bilibili_url_input(self):
        self.assertEqual(
            detect_input_kind("https://www.bilibili.com/video/BV1xx411c7mD"),
            "url",
        )

    def test_detects_local_file_input(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "sample.mp4"
            source.write_bytes(b"fake")
            self.assertEqual(detect_input_kind(str(source)), "file")

    def test_build_output_bundle_uses_artifacts_layout(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bundle = build_output_bundle(Path(tmpdir), "BV1test123")

            self.assertEqual(bundle.root, Path(tmpdir) / "BV1test123")
            self.assertEqual(bundle.transcript_md, bundle.root / "transcript.md")
            self.assertEqual(bundle.summary_md, bundle.root / "summary.md")
            self.assertEqual(bundle.artifacts_dir, bundle.root / "artifacts")
            self.assertEqual(bundle.metadata_json, bundle.artifacts_dir / "metadata.json")
            self.assertEqual(bundle.audio_wav, bundle.artifacts_dir / "audio.wav")


if __name__ == "__main__":
    unittest.main()
