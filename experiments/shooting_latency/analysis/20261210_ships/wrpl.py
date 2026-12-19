"""Minimal reader for a War Thunder client replay (.wrpl): header, packet stream with millisecond timestamps,
and the packet types. Framing follows the public wrpl-inspector library (AGPL, github.com/maxsupermanhd/wrpl-inspector):
  header (1226 bytes, little endian) + settings BLK (SettingsBLKSize bytes) + compressed packet stream
  packet = varsize | type byte (bit 0x10 set = no new timestamp) | 1 byte | [u32 LE ms time] | payload
This reads the user's own saved replay file offline; it does not touch the game.
Usage: python wrpl.py <file.wrpl>   -> wrpl_packets.npz (time_ms, type, payload offset/len) + summary"""
import sys, struct, os, collections, zlib
import numpy as np

HDR = struct.Struct('<4si128s260s128s128s32sib35sI4sQB3sIH30s128sIII48s128s128s2s')
assert HDR.size == 1226


def varsize(b, i):
    f = b[i]
    if f & 0x80:
        if f & 0x40: raise ValueError(f'bad size byte {f:#x} at {i}')
        return f & 0x7F, i + 1
    if f & 0x40: return ((f << 8) | b[i + 1]) ^ 0x4000, i + 2
    if f & 0x20: return ((f << 16) | (b[i + 1] << 8) | b[i + 2]) ^ 0x200000, i + 3
    if f & 0x10: return ((f << 24) | (b[i + 1] << 16) | (b[i + 2] << 8) | b[i + 3]) ^ 0x10000000, i + 4
    return struct.unpack_from('<I', b, i + 1)[0], i + 5


def read(path):
    raw = open(path, 'rb').read()
    h = HDR.unpack_from(raw, 0)
    cstr = lambda x: x.split(b'\0', 1)[0].decode('latin1')
    hdr = dict(magic=h[0].hex(), version=h[1], level=cstr(h[2]), battle_type=cstr(h[4]), results_offset=h[7], session_type=h[10],
               session_id=f'{h[12]:016x}', part=h[13], server=(h[14][1] == 0x5a), settings_size=h[16], start_time=h[19], time_limit=h[20])
    body = raw[HDR.size + hdr['settings_size']: hdr['results_offset'] if hdr['results_offset'] > 0 else None]
    z = body[:64].find(b'\x28\xb5\x2f\xfd')     # newer versions put a few extra bytes before the zstd stream
    if z >= 0:
        body = body[z:]
    if body[:4] == b'\x28\xb5\x2f\xfd':
        import zstandard
        stream = zstandard.ZstdDecompressor().decompressobj().decompress(body)
    else:
        stream = zlib.decompressobj().decompress(body)
    t, typ, off, ln = [], [], [], []
    i, now = 0, 0
    while i < len(stream):
        n, i = varsize(stream, i)
        if n == 0: continue
        p = stream[i:i + n]; i += n
        first = p[0]
        if first & 0x10:
            ty, pay = first ^ 0x10, 2
        else:
            ty = first; now = struct.unpack_from('<I', p, 2)[0]; pay = 6
        if ty == 0: break
        t.append(now); typ.append(ty); off.append(i - n + pay); ln.append(n - pay)
    return hdr, stream, np.array(t), np.array(typ), np.array(off), np.array(ln)


if __name__ == '__main__':
    hdr, stream, t, typ, off, ln = read(sys.argv[1])
    print(hdr)
    print('packets', len(t), 'time span s', t.min() / 1000, t.max() / 1000)
    print('types', dict(collections.Counter(typ.tolist())))
    here = os.path.dirname(os.path.abspath(__file__))
    np.savez(os.path.join(here, 'wrpl_packets.npz'), t=t, typ=typ, off=off, ln=ln, start_time=hdr['start_time'])
    open(os.path.join(here, 'wrpl_stream.bin'), 'wb').write(stream)
