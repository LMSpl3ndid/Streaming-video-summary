import sys
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from common import TranscriptSegment  # noqa: E402
from prepare_summary_input import build_summary_prompt, render_transcript_markdown  # noqa: E402


class PrepareSummaryInputTests(unittest.TestCase):
    def test_renders_readable_transcript_markdown(self):
        segments = [
            TranscriptSegment(start_ms=0, end_ms=1500, text="  大家好，欢迎来到今天的视频。  "),
            TranscriptSegment(start_ms=1500, end_ms=3200, text="我们会介绍 SenseVoiceSmall 的使用。"),
        ]

        transcript = render_transcript_markdown(
            title="测试视频",
            source_label="https://www.bilibili.com/video/BV1test123",
            segments=segments,
        )

        self.assertIn("# 测试视频", transcript)
        self.assertIn("来源：https://www.bilibili.com/video/BV1test123", transcript)
        self.assertIn("[00:00:00 - 00:00:01]", transcript)
        self.assertIn("大家好，欢迎来到今天的视频。", transcript)

    def test_builds_structured_summary_prompt(self):
        prompt = build_summary_prompt(
            title="测试视频",
            transcript_markdown="# Transcript\n内容",
        )

        self.assertIn("请用中文输出结构化笔记", prompt)
        self.assertIn("核心主题", prompt)
        self.assertIn("关键要点", prompt)
        self.assertIn("重要细节", prompt)
        self.assertIn("术语/名词", prompt)
        self.assertIn("# Transcript\n内容", prompt)


if __name__ == "__main__":
    unittest.main()
