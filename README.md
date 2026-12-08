# mtools 4.0.50: out-of-bounds read in conv_stamp() when a directory entry has month 0

`file.c:496` computes `month[DOS_MONTH(dir)-1]`. `DOS_MONTH()` is the 4-bit month
field of the on-disk FAT directory-entry date word, so a malformed image with
month 0 indexes `month[-1]` and reads 4 bytes before the static table
(global-buffer-overflow under `-fsanitize=address`).

Reached from `get_file_data()` when `mtype` or `mcopy` reads a file from such an
image. The value only feeds timestamp arithmetic, so a normal build silently
returns a wrong time; this is a 4-byte OOB read, not memory corruption.
`mdir` is not affected: it formats the month and day numerically.

`month[]` is the only month/day table in the tree and this is its only index, so
the breadth is one site. `directory.c:116` also shifts a negative value
(`(now->tm_year - 80) << 1`) for timestamps before 1980; the patch fixes both.

## Reproduce

    python3 gen_poc.py poc-mtools-month0.img
    mtype -i poc-mtools-month0.img ::A.TXT     # ASan: global-buffer-overflow
    mcopy -i poc-mtools-month0.img ::A.TXT out.txt

## Fix

    patch -p0 < mtools-conv-stamp.patch

Tested on a build of 4.0.50 with AddressSanitizer: the PoC reports nothing,
`mtype` and `mcopy` return the file contents, `mdir` output is unchanged.

Reported to info-mtools@gnu.org on 2026-12-08.

Precedent: dosfstools fixed the same bug in `date_dos2unix()`
(commit 2aad1c83c7d010de36afbe79c9fde22c50aa2f74, 2015, reported by Hanno Böck).
The same code is present in AOSP `platform/external/mtools` (`file.c`, main branch).

## Files

- `mtools-conv-stamp.patch` - the fix for `file.c` and `directory.c`
- `gen_poc.py` - builds the malformed image (2048 bytes, md5 `3a7e8250b065a6b65fc2e85ef47150e5`)
- `poc-mtools-month0.img.b64` - that image, base64 encoded; decode with `base64 -d poc-mtools-month0.img.b64 > poc-mtools-month0.img`
