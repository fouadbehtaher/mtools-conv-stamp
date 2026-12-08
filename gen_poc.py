#!/usr/bin/env python3
import struct, sys
BS = 512
img = bytearray(4 * BS)
bs = bytearray(BS)
bs[0:3] = b'\xEB\x3C\x90'
bs[3:11] = b'MSDOS5.0'
struct.pack_into('<H', bs, 11, BS)      # bytes per sector
bs[13] = 1                              # sectors per cluster
struct.pack_into('<H', bs, 14, 1)       # reserved sectors
bs[16] = 1                              # number of FATs
struct.pack_into('<H', bs, 17, 16)      # root directory entries
struct.pack_into('<H', bs, 19, 4)       # total sectors
bs[21] = 0xF0                           # media descriptor
struct.pack_into('<H', bs, 22, 1)       # sectors per FAT
struct.pack_into('<H', bs, 24, 18)      # sectors per track
struct.pack_into('<H', bs, 26, 1)       # heads
bs[38] = 0x29
struct.pack_into('<I', bs, 39, 0x12345678)
bs[43:54] = b'NO NAME    '
bs[54:62] = b'FAT12   '
bs[510] = 0x55
bs[511] = 0xAA
img[0:BS] = bs
fat = bytearray(BS)
fat[0:3] = b'\xF0\xFF\xFF'
fat[3] = 0xFF                           # FAT12 entry 2 = 0xFFF (end of chain)
fat[4] = (fat[4] & 0xF0) | 0x0F
img[BS:2*BS] = fat
root = 2 * BS
e = bytearray(32)
e[0:8] = b'A       '
e[8:11] = b'TXT'
e[11] = 0x20                            # archive attribute
struct.pack_into('<H', e, 22, 0x0021)   # time 00:01
struct.pack_into('<H', e, 24, 0x0001)   # date: year 1980, month 0, day 1
struct.pack_into('<H', e, 26, 2)        # first cluster
struct.pack_into('<I', e, 28, 3)        # size
img[root:root+32] = e
img[3*BS:3*BS+3] = b'abc'
open(sys.argv[1], 'wb').write(img)
