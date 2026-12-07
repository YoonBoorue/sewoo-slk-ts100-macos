"""Encode a monochrome SEWOO SLK-TS100 receipt and submit it to macOS CUPS."""

import struct
import subprocess

WIDTH = 576
MAX_RECEIPT_ROWS = 100000
DEFAULT_CUT_MARGIN_MM = 16
# Short raster blocks match the transfer pattern used by the TS100 Mac filter.
TS100_BAND_ROWS = 24
INK_BITS = bytes(range(255, -1, -1))

def validate_raster(bits, height):
    if type(height) is not int or not 80 <= height <= MAX_RECEIPT_ROWS or len(bits) != WIDTH // 8 * height:
        raise ValueError("출력 이미지 크기가 맞지 않습니다.")
    if bits.count(255) == len(bits):
        raise ValueError("인쇄할 획이 없습니다. 문장을 확인해 주세요.")


def ts100_strip(bits, height, cut_margin_mm):
    validate_raster(bits, height)
    if type(cut_margin_mm) is not int or not 8 <= cut_margin_mm <= 32:
        raise ValueError("절삭 여백은 8~32mm로 설정해 주세요.")
    row_bytes = WIDTH // 8
    # Crop only the two outer white margins. Interior white rows are artwork:
    # in this rotated image they can be the space between the two stems of ㅔ.
    first = (len(bits) - len(bits.lstrip(b"\xff"))) // row_bytes
    last = (len(bits.rstrip(b"\xff")) + row_bytes - 1) // row_bytes
    return ts100_model_strip(bits[first*row_bytes:last*row_bytes], cut_margin_mm)


def ts100_model_strip(artwork, cut_margin_mm):
    # Captured from the Windows SEWOO SLK-TS100 driver, including the feed
    # after every band. Keep interior white pixels in the raster itself.
    row_bytes = WIDTH // 8
    band_bytes = TS100_BAND_ROWS * row_bytes
    out = bytearray(bytes.fromhex("1b 40 1d 55 42 01 18"))
    header = b"\x1dv0\x00" + struct.pack("<HH", row_bytes, TS100_BAND_ROWS)
    advance = bytes([0x1b, 0x4a, TS100_BAND_ROWS])
    # One empty 24-dot band supplies the 3 mm leading allowance.
    out.extend(header + bytes(band_bytes) + advance)
    for start in range(0, len(artwork), band_bytes):
        pixels = artwork[start:start+band_bytes].translate(INK_BITS)
        out.extend(header)
        out.extend(pixels.ljust(band_bytes, b"\x00"))
        out.extend(advance)
    # Account for the white fill in the last band before requesting the
    # cut allowance. The driver's end feed uses 1/180-inch motion units.
    padding_rows = (-len(artwork) // row_bytes) % TS100_BAND_ROWS
    units = round(cut_margin_mm * 180 / 25.4 - padding_rows * 180 / 203)
    out.extend(bytes.fromhex("1d 50 00 b4"))
    full_steps, remainder = divmod(units, TS100_BAND_ROWS)
    out.extend(advance * full_steps)
    if remainder:
        out.extend(bytes([0x1b, 0x4a, remainder]))
    # Advance the final print position to the cutter after the requested margin.
    out.extend(bytes.fromhex("1d 50 00 00 1d 56 42 00"))
    return bytes(out)


def print_raster(bits, height, *, queue, cut_margin_mm=DEFAULT_CUT_MARGIN_MM):
    """Return the local lp submission message. Each call submits one receipt."""
    data = ts100_strip(bits, height, cut_margin_mm)
    result = subprocess.run(
        ["/usr/bin/lp", "-d", queue, "-o", "raw"],
        input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace").strip())
    return result.stdout.decode(errors="replace").strip()
