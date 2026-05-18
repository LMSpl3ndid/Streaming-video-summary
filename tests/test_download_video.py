import sys
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from download_video import build_yt_dlp_command  # noqa: E402


class DownloadVideoTests(unittest.TestCase):
    def test_builds_basic_yt_dlp_command(self):
        artifacts_dir = Path("/tmp/output/artifacts")
        command = build_yt_dlp_command(
            "https://www.bilibili.com/video/BV1xx411c7mD",
            artifacts_dir,
            None,
        )

        self.assertEqual(command[0], "yt-dlp")
        self.assertIn("--write-info-json", command)
        self.assertIn("--print", command)
        self.assertIn("after_move:filepath", command)
        self.assertIn(str(artifacts_dir / "source.%(ext)s"), command)

    def test_includes_cookie_file_when_provided(self):
        artifacts_dir = Path("/tmp/output/artifacts")
        command = build_yt_dlp_command(
            "https://www.bilibili.com/video/BV1xx411c7mD",
            artifacts_dir,
            Path("/tmp/cookies.txt"),
        )

        self.assertIn("--cookies", command)
        self.assertIn("/tmp/cookies.txt", command)


if __name__ == "__main__":
    unittest.main()
