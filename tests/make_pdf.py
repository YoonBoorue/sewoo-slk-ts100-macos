"""Create a self-contained, single-page test document for the macOS print dialog."""
import pathlib
import sys

drawing = b"0 g 16 275 160 3 re f 16 264 160 3 re f\nBT /F1 15 Tf 16 292 Td (SEWOO SLK-TS100) Tj ET\n"
objects = [
    b"<< /Type /Catalog /Pages 2 0 R >>",
    b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 226.77 425.20] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
    b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    b"<< /Length %d >>\nstream\n" % len(drawing) + drawing + b"endstream",
]
pdf = bytearray(b"%PDF-1.4\n")
offsets = [0]
for i, obj in enumerate(objects, 1):
    offsets.append(len(pdf))
    pdf.extend(b"%d 0 obj\n" % i + obj + b"\nendobj\n")
xref = len(pdf)
pdf.extend(b"xref\n0 %d\n0000000000 65535 f \n" % len(offsets))
for offset in offsets[1:]:
    pdf.extend(b"%010d 00000 n \n" % offset)
pdf.extend(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(offsets), xref))
pathlib.Path(sys.argv[1]).write_bytes(pdf)
