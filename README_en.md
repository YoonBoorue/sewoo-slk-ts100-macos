# SEWOO SLK-TS100 macOS Receipt Printer Driver

[한국어](README.md) | English

**[Download the Mac installer (.pkg)](https://github.com/YoonBoorue/sewoo-slk-ts100-macos/releases/latest/download/SEWOO-SLK-TS100-macOS.pkg)**

One package works on Intel and Apple Silicon Macs. Printing from Preview or another Mac app requires no compiler, Python, or Terminal.

This independent driver prints text, line art, and images on the USB SEWOO SLK-TS100. It uses 80 mm thermal paper with a 576-dot printable width at 203 dpi (about 72 mm). Direct image printing and cutting consecutive receipts have been observed on an iMac with this printer. Automated tests on macOS 15 install the package and render a PDF through the system print filters. Physical output from the new print-dialog route still needs confirmation on the printer. Other printer models, 58 mm rolls, and network interfaces are untested.

## Install and print

1. Connect the printer’s USB data port to the Mac and switch on the printer.
2. Download **SEWOO-SLK-TS100-macOS.pkg** using the link above. Double-click it in Downloads, select **Continue → Install**, and authenticate as a Mac administrator. This release has no Apple Developer ID Installer signature or Apple notarization. If macOS displays an unidentified-developer warning, check the release source and consult [Apple’s guide to opening downloaded software](https://support.apple.com/en-us/102445).
3. Open **System Settings → Printers & Scanners → Add Printer, Scanner, or Fax**. On older Macs, use **System Preferences → Printers & Scanners → +**. Select the USB device. It may appear as **Receipt Printer**.
4. Enter **SEWOO_SLK_TS100_Open** as the name. Under **Use → Select Software**, search for **SLK-TS100 Open**. If it is missing, select **Use → Other**, press **Command-Shift-G**, and enter the path below. Choose the file and click **Add**.

   ```text
   /Library/Printers/PPDs/Contents/Resources/SEWOO-SLK-TS100-Open.ppd
   ```

5. Open the test PDF in Preview, press **⌘P**, choose the new printer and **80 x 150 mm**, then print. Look for the model name, two separate horizontal lines, and one cut. For longer documents select **80 x 297 mm**. For larger originals such as A4, use **Scale to Fit** and check both edges in the preview. [Download the test PDF](https://github.com/YoonBoorue/sewoo-slk-ts100-macos/releases/latest/download/TS100-test.pdf)

### Optional terminal setup

Run `/usr/sbin/lpinfo -v` and copy the complete USB URI for the printer. Replace the quoted placeholder below. Use a new queue name if the example name is already taken.

```sh
sudo /usr/sbin/lpadmin -p SEWOO_SLK_TS100_Open -E \
  -v 'paste the actual usb:// URI here' \
  -P /Library/Printers/PPDs/Contents/Resources/SEWOO-SLK-TS100-Open.ppd \
  -o printer-is-shared=false
lp -d SEWOO_SLK_TS100_Open -o media=Roll80x150 ~/Downloads/TS100-test.pdf
```

This driver requires macOS support for third-party PPDs and CUPS raster filters. [CUPS raster drivers](https://www.cups.org/doc/raster-driver.html), [CUPS printer administration](https://www.cups.org/doc/man-lpadmin.html)

## Use it from Python

Copy `ts100.py` into your project. Direct printing requires Python 3 and a local USB queue pointing to the SLK-TS100. If you already have a working USB queue, such as `SEWOO_SLK_TS100`, you can use its name and skip installing the native filter. Check available queue names with `lpstat -v`.

The following standard-library example prints two horizontal lines on one receipt.

```python
from ts100 import WIDTH, print_raster

height = 120
stride = WIDTH // 8
bits = bytearray([255]) * (height * stride)
for y in (30, 31, 64, 65):
    start = y * stride + 8
    bits[start:start + 48] = bytes(48)

print(print_raster(bytes(bits), height, queue="SEWOO_SLK_TS100_Open"))
```

To print a PNG with Pillow, prepare the image at 576 pixels wide. This example places transparent pixels on white before converting to monochrome.

```python
from PIL import Image
from ts100 import print_raster

with Image.open("receipt.png") as src:
    rgba = src.convert("RGBA")
    page = Image.new("RGB", rgba.size, "white")
    page.paste(rgba, mask=rgba.getchannel("A"))
    if page.width != 576:
        raise ValueError("Prepare the artwork at 576 pixels wide.")
    mono = page.convert("L").point(lambda p: 255 if p >= 128 else 0, mode="1")
    print(print_raster(mono.tobytes(), mono.height, queue="SEWOO_SLK_TS100_Open"))
```

Use 576 pixels per row and 80 to 100,000 rows, packed row by row, most significant bit first, with white set to 1. To get encoded bytes without submitting a job, call `ts100_strip(bits, height, 16)`. `print_raster` submits one raw CUPS job and returns its submission message. Check the printer to confirm physical output. Send ordinary PDFs using the regular print dialog or the PDF command above.

## Spacing and cutting

The encoder trims blank rows before and after the artwork and preserves every white row between marks, including gaps within a letter. It sends 24 rows at a time and accounts for the final band’s padding before feeding the paper to the cutter. The leading allowance is about 3 mm and the trailing allowance is 16 mm, both measured in the paper-feed direction. Python accepts whole values from 8 to 32 for `cut_margin_mm`. The Mac filter uses 16 mm, cuts once per nonempty page, and skips fully blank pages. Its monochrome threshold suits text, logos, and line art.

## Troubleshooting and removal

| Symptom | What to check |
| --- | --- |
| No USB printer in the Add window | Open **System Information → Hardware → USB**. Unplug the printer, reconnect it, and reopen System Information. If no entry appears, check the printer-side data port, power, and cable. |
| Filter error | Check that installation completed and the queue uses **SEWOO SLK-TS100 Open**. |
| Unexpected symbols or paused queue | Check the paper and queue before submitting another copy. Check USB and power, then resume the affected queue. Some output may repeat when a job resumes. |
| Unexpected margins | Check the roll size and scale in Preview. The 16 mm cut allowance runs along the paper-feed direction. |

Use `lpstat -p -v` for queues and connections or `lpstat -o` for pending jobs. For detailed diagnostics, enable logging with `sudo cupsctl --debug-logging`, reproduce the issue once, then run `tail -n 100 /var/log/cups/error_log`. Restore normal logging with `sudo cupsctl --no-debug-logging`. Remove user names, device identifiers, and document names before posting log excerpts.

To uninstall, wait for the queue to finish and remove it in **Printers & Scanners**. To also remove the driver files, use Finder’s **Go → Go to Folder** to locate these two files and move them to the Trash. The Mac may ask for administrator approval.

- `/Library/Printers/SEWOOOpen/SLKTS100/rastertots100`
- `/Library/Printers/PPDs/Contents/Resources/SEWOO-SLK-TS100-Open.ppd`

## Build and license

For development, install Xcode Command Line Tools, run `make` in the repository, then `python3 -m unittest discover -s tests -v`. Use `sudo make install` to install a local build or `bash packaging/build.sh 1.0.0` to build the universal installer. The tests cover raster parity, cuts, multipage documents, copies, and malformed input.

Distributed under the MIT License. SEWOO is the printer manufacturer. This project is independently maintained. [License](LICENSE)
