/* CUPS raster filter for the SEWOO SLK-TS100, 80 mm USB model. */
#include <cups/raster.h>
#include <fcntl.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

enum { WIDTH = 576, ROW_BYTES = WIDTH / 8, BAND = 24, MAX_ROWS = 100000 };

static int put_bytes(const unsigned char *data, size_t count)
{
    return fwrite(data, 1, count, stdout) == count;
}

static int emit_band(const unsigned char *pixels)
{
    const unsigned char header[] = {0x1d, 'v', '0', 0, ROW_BYTES, 0, BAND, 0};
    const unsigned char advance[] = {0x1b, 'J', BAND};
    return put_bytes(header, sizeof header) &&
           put_bytes(pixels, BAND * ROW_BYTES) && put_bytes(advance, sizeof advance);
}

static int emit_page(const unsigned char *pixels, unsigned rows)
{
    const unsigned char init[] = {0x1b, '@', 0x1d, 'U', 'B', 1, BAND};
    const unsigned char feed_units[] = {0x1d, 'P', 0, 180};
    const unsigned char cut[] = {0x1d, 'P', 0, 0, 0x1d, 'V', 'B', 0};
    unsigned char band[BAND * ROW_BYTES] = {0};
    if (!put_bytes(init, sizeof init) || !emit_band(band)) return 0;
    for (unsigned row = 0; row < rows; row += BAND) {
        unsigned n = rows - row < BAND ? rows - row : BAND;
        memset(band, 0, sizeof band);
        memcpy(band, pixels + row * ROW_BYTES, n * ROW_BYTES);
        if (!emit_band(band)) return 0;
    }
    unsigned padding = (BAND - rows % BAND) % BAND;
    int remaining = (int)lround(16 * 180 / 25.4 - padding * 180.0 / 203);
    if (!put_bytes(feed_units, sizeof feed_units)) return 0;
    while (remaining > 0) {
        unsigned char step = remaining > BAND ? BAND : (unsigned char)remaining;
        const unsigned char advance[] = {0x1b, 'J', step};
        if (!put_bytes(advance, sizeof advance)) return 0;
        remaining -= step;
    }
    return put_bytes(cut, sizeof cut);
}

static int print_page(cups_raster_t *raster, const cups_page_header2_t *h)
{
    if (h->HWResolution[0] != 203 || h->HWResolution[1] != 203 ||
        h->cupsColorOrder != CUPS_ORDER_CHUNKED ||
        (h->cupsColorSpace != CUPS_CSPACE_K && h->cupsColorSpace != CUPS_CSPACE_W &&
         h->cupsColorSpace != CUPS_CSPACE_SW) ||
        (h->cupsBitsPerPixel != 8 && h->cupsBitsPerPixel != 1) ||
        h->cupsBitsPerColor != h->cupsBitsPerPixel ||
        !h->cupsWidth || h->cupsWidth > 641 || !h->cupsHeight || h->cupsHeight > MAX_ROWS ||
        h->cupsBytesPerLine < (h->cupsWidth * h->cupsBitsPerPixel + 7) / 8 ||
        h->cupsBytesPerLine > 1024) {
        fputs("ERROR: Unsupported raster. Select the TS100 203 dpi monochrome roll preset.\n", stderr);
        return 0;
    }
    unsigned char input[1024];
    unsigned char *page = calloc(h->cupsHeight, ROW_BYTES);
    if (!page) return 0;
    unsigned first = h->cupsHeight, end = 0;
    int offset = ((int)h->cupsWidth - WIDTH) / 2;
    for (unsigned row = 0; row < h->cupsHeight; ++row) {
        if (cupsRasterReadPixels(raster, input, h->cupsBytesPerLine) != h->cupsBytesPerLine) {
            fputs("ERROR: Incomplete raster page.\n", stderr);
            free(page);
            return 0;
        }
        for (int x = 0; x < WIDTH; ++x) {
            int source = x + offset;
            if (source < 0 || (unsigned)source >= h->cupsWidth) continue;
            int high = h->cupsBitsPerPixel == 8 ? input[source] >= 128 :
                       (input[source / 8] & (128 >> (source % 8))) != 0;
            if (high == (h->cupsColorSpace == CUPS_CSPACE_K)) {
                page[row * ROW_BYTES + x / 8] |= (unsigned char)(128 >> (x % 8));
                if (first > row) first = row;
                end = row + 1;
            }
        }
    }
    int ok = 1;
    if (end) {
        unsigned copies = h->NumCopies ? h->NumCopies : 1;
        for (unsigned i = 0; i < copies && ok; ++i)
            ok = emit_page(page + first * ROW_BYTES, end - first);
    }
    free(page);
    return ok;
}

int main(int argc, char **argv)
{
    if (argc != 6 && argc != 7) return 1;
    int fd = argc == 7 ? open(argv[6], O_RDONLY) : STDIN_FILENO;
    if (fd < 0) { perror("ERROR: open"); return 1; }
    cups_raster_t *raster = cupsRasterOpen(fd, CUPS_RASTER_READ);
    if (!raster) { close(fd); return 1; }
    cups_page_header2_t h;
    unsigned pages = 0;
    int ok = 1;
    while (ok && cupsRasterReadHeader2(raster, &h)) {
        ++pages;
        ok = print_page(raster, &h);
    }
    if (cupsRasterErrorString() && *cupsRasterErrorString()) {
        fprintf(stderr, "ERROR: %s\n", cupsRasterErrorString());
        ok = 0;
    }
    cupsRasterClose(raster);
    close(fd);
    return ok && pages && fflush(stdout) == 0 ? 0 : 1;
}
