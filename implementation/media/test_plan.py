"""Synthetic-only tests; independent equations reused from SRW3 authored tests."""
import struct,json
import sector_math as p
import plan_media as m
def polynomial_product(a, b):
    # Independent schoolbook polynomial multiplication then reduction.
    value = 0
    for k in range(8):
        if (b >> k) & 1:
            value ^= a << k
    for k in range(14, 7, -1):
        if (value >> k) & 1:
            value ^= 0x11d << (k - 8)
    return value


def long_division_pair(values):
    # Generator (x+1)(x+alpha) = x^2 + 3*x + 2.
    work = list(values) + [0, 0]
    for i in range(len(values)):
        feedback = work[i]
        work[i] ^= feedback
        work[i + 1] ^= polynomial_product(feedback, 3)
        work[i + 2] ^= polynomial_product(feedback, 2)
    return work[-2:]


def reference_crc(data):
    value = 0
    for byte in data:
        value ^= byte
        for _ in range(8):
            carry = value & 1
            value >>= 1
            if carry:
                value ^= 0xd8018001
    return struct.pack('<I', value)


def reference_sector(lba, payload, submode=8):
    s = bytearray(p.RAW)
    s[:12] = p.SYNC
    n = lba + 150
    for i, v in enumerate((n // 4500, n // 75 % 60, n % 75)):
        s[12 + i] = (v // 10 << 4) | (v % 10)
    s[15] = 2
    s[16:24] = bytes([0, 0, submode, 0]) * 2
    s[24:2072] = payload
    s[2072:2076] = reference_crc(s[16:2072])
    s[12:16] = b'\0' * 4
    # Direct Annex A word matrix, independent of production interleave function.
    for byte_lane in range(2):
        for col in range(43):
            values = [s[12 + 2 * (row * 43 + col) + byte_lane] for row in range(24)]
            first, second = long_division_pair(values)
            s[2076 + col * 2 + byte_lane] = first
            s[2162 + col * 2 + byte_lane] = second
        for diagonal in range(26):
            values = [s[12 + 2 * ((44 * row + 43 * diagonal) % 1118) + byte_lane] for row in range(43)]
            first, second = long_division_pair(values)
            s[2248 + diagonal * 2 + byte_lane] = first
            s[2300 + diagonal * 2 + byte_lane] = second
    s[12:15] = p.address(lba)
    s[15] = 2
    return bytes(s)


def number(n, width):
    return n.to_bytes(width, 'little') + n.to_bytes(width, 'big')


def dir_record(name, lba, size, flags=0):
    r = bytearray(33 + len(name) + (not len(name) % 2))
    r[0] = len(r)
    r[2:10] = number(lba, 4)
    r[10:18] = number(size, 4)
    r[25] = flags
    r[28:32] = number(1, 2)
    r[32] = len(name)
    r[33:33 + len(name)] = name
    return bytes(r)


def directory(rows):
    b = b''.join(rows)
    return b + b'\0' * (p.DATA - len(b))



if __name__=='__main__':
 payload=bytes((i*47+i//13)%256 for i in range(2048))
 for lba in (22,232484,232534):
  for mode in (8,9,137):
   ref=reference_sector(lba,payload,mode)
   assert p.regenerated(ref)==ref and p.validate_sector(ref,lba)==payload
 rows=[dir_record(b'\0',22,2048,2),dir_record(b'\1',22,2048,2),dir_record(b'SLPS_025.29;1',100,2048),dir_record(b'SYSTEM.CNF;1',101,61)]
 old=directory(rows);new,used=m.root_edit(old,{'WRAP.EXE':(232484,38912),'SKIP.BIN':(232503,65536)},59)
 parsed=p.directory_records(new);assert len(parsed)==6 and parsed[0]['id']==b'\0'
 assert {x['id']:x['lba']for x in parsed}[b'SLPS_025.29;1']==100
 try:m.root_edit(new,{'WRAP.EXE':(232484,38912),'SKIP.BIN':(232503,65536)},59)
 except ValueError:pass
 else:raise AssertionError('duplicate names accepted')
 print(json.dumps({'status':'PASS','synthetic_sector_cases':9,'independent_polynomial_reference':True,'root_original_preservation':True,'duplicate_name_rejected':True,'game_media_read':False}))
