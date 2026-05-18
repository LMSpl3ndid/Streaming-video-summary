import sys
import types
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from transcribe import MissingTimestampError, parse_segments, resolve_device  # noqa: E402


class TranscribeTests(unittest.TestCase):
    def test_resolve_device_prefers_explicit_device(self):
        self.assertEqual(resolve_device("cpu"), "cpu")

    def test_resolve_device_prefers_cuda_over_mps(self):
        fake_torch = types.SimpleNamespace(
            cuda=types.SimpleNamespace(is_available=lambda: True),
            backends=types.SimpleNamespace(
                mps=types.SimpleNamespace(is_available=lambda: True)
            ),
        )
        self.assertEqual(resolve_device("auto", torch_module=fake_torch), "cuda")

    def test_resolve_device_uses_mps_when_cuda_unavailable(self):
        fake_torch = types.SimpleNamespace(
            cuda=types.SimpleNamespace(is_available=lambda: False),
            backends=types.SimpleNamespace(
                mps=types.SimpleNamespace(is_available=lambda: True)
            ),
        )
        self.assertEqual(resolve_device("auto", torch_module=fake_torch), "mps")

    def test_resolve_device_falls_back_to_cpu(self):
        fake_torch = types.SimpleNamespace(
            cuda=types.SimpleNamespace(is_available=lambda: False),
            backends=types.SimpleNamespace(
                mps=types.SimpleNamespace(is_available=lambda: False)
            ),
        )
        self.assertEqual(resolve_device("auto", torch_module=fake_torch), "cpu")

    def test_parses_sentence_info_segments(self):
        result = {
            "text": "你好世界",
            "sentence_info": [
                {"text": "你好", "start": 0, "end": 1200},
                {"text": "世界", "start": 1200, "end": 2600},
            ],
        }

        segments = parse_segments(result)

        self.assertEqual(len(segments), 2)
        self.assertEqual(segments[0].text, "你好")
        self.assertEqual(segments[1].start_ms, 1200)
        self.assertEqual(segments[1].end_ms, 2600)

    def test_parses_timestamp_pairs(self):
        result = {
            "text": "第一句 第二句",
            "sentence_info": [
                {"text": "第一句", "timestamp": [[0, 900]]},
                {"text": "第二句", "timestamp": [[900, 1800]]},
            ],
        }

        segments = parse_segments(result)

        self.assertEqual([segment.start_ms for segment in segments], [0, 900])
        self.assertEqual([segment.end_ms for segment in segments], [900, 1800])

    def test_raises_when_no_timestamp_is_available(self):
        with self.assertRaises(MissingTimestampError):
            parse_segments({"text": "只有文字"})


if __name__ == "__main__":
    unittest.main()
