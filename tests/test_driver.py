"""Printer-free parity tests with synthetic CUPS v1 (RaSt) pages."""
import pathlib
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from ts100 import print_raster, ts100_strip

ROOT = pathlib.Path(__file__).resolve().parents[1]
FILTER = ROOT / "rastertots100"
HEIGHT = 84


def artwork():
    # Exercise both raster edges, full white interior bands and an unaligned end.
    bits = bytearray(b"\xff" * (72 * HEIGHT))
    for y in (3, 4, 30, 74):
        bits[72*y] = 0x7f
        bits[72*y + 36] = 0x5a
        bits[72*y + 71] = 0xfe
    return bytes(bits)


def raster_page(bits, width=576, depth=8, color=0, dpi=203, copies=1):
    fields = [0] * 41
    # cups_page_header_t: numeric fields follow four 64-byte strings.
    fields[5:7] = [dpi, dpi]
    fields[21] = copies
    stride = (width * depth + 7) // 8
    fields[29:37] = [width, HEIGHT, 0, depth, depth, stride, 0, color]
    pixels = bytearray(stride * HEIGHT)
    for y in range(HEIGHT):
        for x in range(width):
            ix = x - (width - 576) // 2
            white = not 0 <= ix < 576 or bool(bits[y * 72 + ix // 8] & (128 >> (ix % 8)))
            high = white if color != 3 else not white
            if high and depth == 8:
                pixels[y * stride + x] = 255
            elif high:
                pixels[y * stride + x // 8] |= 128 >> (x % 8)
    return bytes(256) + struct.pack(">41I", *fields) + pixels


class EncoderTests(unittest.TestCase):
    def test_bands_and_cut(self):
        bits = artwork()
        data = ts100_strip(bits, HEIGHT, 16)
        self.assertTrue(data.startswith(bytes.fromhex("1b401d55420118")))
        pos = 7
        decoded = bytearray()
        for _ in range(4):  # one leading band and exactly 72 artwork rows
            self.assertEqual(data[pos:pos + 8], bytes.fromhex("1d76300048001800"))
            decoded.extend(data[pos + 8:pos + 1736])
            self.assertEqual(data[pos + 1736:pos + 1739], bytes.fromhex("1b4a18"))
            pos += 1739
        self.assertEqual(decoded[:1728], bytes(1728))
        self.assertEqual(decoded[1728:], bytes(b ^ 255 for b in bits[3*72:75*72]))
        self.assertEqual(data[pos:], bytes.fromhex("1d5000b4" + "1b4a18"*4 + "1b4a11" + "1d5000001d564200"))

    def test_reject_empty(self):
        with self.assertRaises(ValueError):
            ts100_strip(bytes([255]) * 72 * HEIGHT, HEIGHT, 16)

    @patch("ts100.subprocess.run")
    def test_raw_submission(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, b"request id is ts-1\n", b"")
        self.assertEqual(print_raster(artwork(), HEIGHT, queue="ts"), "request id is ts-1")
        self.assertEqual(run.call_args.args[0], ["/usr/bin/lp", "-d", "ts", "-o", "raw"])
        self.assertEqual(run.call_args.kwargs["input"], ts100_strip(artwork(), HEIGHT, 16))


@unittest.skipUnless(FILTER.is_file(), "Build the native CUPS filter with make")
class NativeTests(unittest.TestCase):
    def invoke(self, data):
        return subprocess.run([str(FILTER), "1", "user", "test", "1", ""],
                              input=b"RaSt" + data, capture_output=True)

    def test_multipage_parity(self):
        bits = artwork()
        for width, depth, color in [(576, 1, 0), (640, 8, 0), (576, 1, 3), (640, 8, 18)]:
            with self.subTest(width=width, depth=depth, color=color):
                pages = raster_page(bits, width, depth, color, copies=2) + raster_page(bits)
                result = self.invoke(pages)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, ts100_strip(bits, HEIGHT, 16) * 3)

    def test_truncated_and_wrong_resolution(self):
        for data in [raster_page(artwork())[:-100], raster_page(artwork(), dpi=180)]:
            result = self.invoke(data)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")

    def test_blank_page(self):
        result = self.invoke(raster_page(bytes([255]) * 72 * HEIGHT))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
