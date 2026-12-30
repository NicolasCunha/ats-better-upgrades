#!/usr/bin/env python3
"""Extrai as definições de texto (.sii/.sui) de um arquivo .scs do jogo (HashFS v2).

Uso: python tools/scs.py <arquivo.scs> <pasta de destino>
Os arquivos extraídos são da SCS: não os coloque no repositório.
"""
import struct
import sys
import zlib
from pathlib import Path

M = (1 << 64) - 1
K0, K1, K2, K3 = 0xc3a5c85c97cb3127, 0xb492b66fbe98f273, 0x9ae16a3b2f90404f, 0xc949d7c7509e6557


def _f64(s, i): return struct.unpack_from("<Q", s, i)[0]
def _f32(s, i): return struct.unpack_from("<I", s, i)[0]
def _rot(v, n): return ((v >> n) | (v << (64 - n))) & M if n else v
def _mix(v): return v ^ (v >> 47)


def _h16(u, v):
    mul = 0x9ddfea08eb382d69
    a = _mix(((u ^ v) * mul) & M)
    return (_mix(((v ^ a) * mul) & M) * mul) & M


def _weak(s, i, a, b):
    w, x, y, z = struct.unpack_from("<4Q", s, i)
    a = (a + w) & M
    b = _rot((b + a + z) & M, 21)
    c = a
    a = (a + x + y) & M
    return (a + z) & M, (b + _rot(a, 44) + c) & M


def city64(s):
    """CityHash64 1.0.3, a versão que o jogo usa. A 1.1 dá resultados diferentes."""
    n = len(s)
    if n == 0:
        return K2
    if n < 4:
        y, z = s[0] + (s[n >> 1] << 8), n + (s[-1] << 2)
        return (_mix((y * K2 ^ z * K3) & M) * K2) & M
    if n <= 8:
        return _h16(n + (_f32(s, 0) << 3), _f32(s, n - 4))
    if n <= 16:
        a, b = _f64(s, 0), _f64(s, n - 8)
        return _h16(a, _rot((b + n) & M, n)) ^ b
    if n <= 32:
        a, b = _f64(s, 0) * K1 & M, _f64(s, 8)
        c, d = _f64(s, n - 8) * K2 & M, _f64(s, n - 16) * K0 & M
        return _h16((_rot((a - b) & M, 43) + _rot(c, 30) + d) & M, (a + _rot(b ^ K3, 20) - c + n) & M)
    if n <= 64:
        def half(z, a, p, q):
            b, c = _rot((a + z) & M, 52), _rot(a, 37)
            a = (a + p) & M
            c = (c + _rot(a, 7)) & M
            a = (a + q) & M
            return (a + z) & M, (b + _rot(a, 31) + c) & M
        vf, vs = half(_f64(s, 24), (_f64(s, 0) + (n + _f64(s, n - 16)) * K0) & M, _f64(s, 8), _f64(s, 16))
        wf, ws = half(_f64(s, n - 8), (_f64(s, 16) + _f64(s, n - 32)) & M, _f64(s, n - 24), _f64(s, n - 16))
        r = _mix(((vf + ws) * K2 + (wf + vs) * K0) & M)
        return (_mix((r * K0 + vs) & M) * K2) & M
    x = _f64(s, n - 40)
    y = (_f64(s, n - 16) + _f64(s, n - 56)) & M
    z = _h16((_f64(s, n - 48) + n) & M, _f64(s, n - 24))
    v, w = _weak(s, n - 64, n, z), _weak(s, n - 32, (y + K1) & M, x)
    x = (x * K1 + _f64(s, 0)) & M
    for i in range(0, (n - 1) & ~63, 64):
        x = _rot((x + y + v[0] + _f64(s, i + 8)) & M, 37) * K1 & M
        y = _rot((y + v[1] + _f64(s, i + 48)) & M, 42) * K1 & M
        x ^= w[1]
        y = (y + v[0] + _f64(s, i + 40)) & M
        z = _rot((z + w[0]) & M, 33) * K1 & M
        v = _weak(s, i, v[1] * K1 & M, (x + w[0]) & M)
        w = _weak(s, i + 32, (z + w[1]) & M, (y + _f64(s, i + 16)) & M)
        z, x = x, z
    return _h16((_h16(v[0], w[0]) + _mix(y) * K1 + z) & M, (_h16(v[1], w[1]) + x) & M)


class Archive:
    def __init__(self, path):
        self.file = open(path, "rb")
        magic, version, salt, _, count, entries_len, _, meta_len, entries_at, meta_at = struct.unpack(
            "<4sHH4sIIIIQQ", self.file.read(44))
        if magic != b"SCS#" or version != 2 or salt:
            sys.exit(f"{path}: não é um HashFS v2 sem salt")
        self.file.seek(entries_at)
        table = zlib.decompress(self.file.read(entries_len))
        self.file.seek(meta_at)
        self.meta = zlib.decompress(self.file.read(meta_len))
        self.entries = {}
        for i in range(count):
            name, *entry = struct.unpack_from("<QIHH", table, i * 16)
            self.entries[name] = entry

    def read(self, path):
        """Conteúdo de um arquivo ou pasta, ou None se não existir."""
        first, count, _ = self.entries.get(city64(path.encode()), (0, 0, 0))
        for i in range(count):
            word = struct.unpack_from("<I", self.meta, (first + i) * 4)[0]
            if word >> 24 in (128, 129):  # arquivo comum, pasta
                packed, _, _, block = struct.unpack_from("<4I", self.meta, (word & 0xffffff) * 4)
                self.file.seek(block * 16)
                data = self.file.read(packed & 0xfffffff)
                return zlib.decompress(data) if packed >> 28 else data
        return None

    def walk(self, folder=""):
        listing = self.read(folder)
        if listing is None:
            return
        count = struct.unpack_from("<I", listing)[0]
        at = 4 + count
        for size in listing[4:4 + count]:
            name = listing[at:at + size].decode()
            at += size
            path = f"{folder}/{name.lstrip('/')}".lstrip("/")
            if name.startswith("/"):
                yield from self.walk(path)
            else:
                yield path


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    archive, target, total = Archive(sys.argv[1]), Path(sys.argv[2]).resolve(), 0
    for name in archive.walk():
        path = (target / name).resolve()
        if path.suffix not in (".sii", ".sui") or target not in path.parents:
            continue
        data = archive.read(name)
        if data is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            total += 1
    print(f"{total} arquivos em {target}")


if __name__ == "__main__":
    main()
