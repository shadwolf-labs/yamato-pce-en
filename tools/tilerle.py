"""Byte-plane tile RLE (resident $4AD5, command 1 of the $4510 list interpreter).
Four passes over `tiles` 8x8 BG tiles (16 words each): low bytes of words 0-7, high bytes of words 0-7,
low bytes of words 8-15, high bytes of words 8-15. Each pass: 8 bytes per tile. Control byte c:
c < $80 -> c literal bytes; c >= $80 -> next byte repeated (c & $7F) times. Runs continue across tiles."""
def decode(src, pos, tiles, planes=4):
    if tiles == 0: tiles = 256
    words = [0] * (tiles * 16); start = pos
    for p in range(planes):
        out = bytearray(); n = tiles * 8
        while len(out) < n:
            c = src[pos]; pos += 1
            if c & 0x80: out += bytes([src[pos]]) * (c & 0x7F); pos += 1
            else: out += src[pos:pos + c]; pos += c
        out = out[:n]
        half, hi = p >> 1, p & 1
        for t in range(tiles):
            for r in range(8):
                i = t * 16 + half * 8 + r
                if hi: words[i] |= out[t * 8 + r] << 8
                else: words[i] |= out[t * 8 + r]
    return words, pos - start

def encode(words, tiles, planes=4):
    from rlecore import encode_stream
    res = bytearray()
    for p in range(planes):
        half, hi = p >> 1, p & 1
        data = bytes(((words[t * 16 + half * 8 + r] >> (8 if hi else 0)) & 0xFF) for t in range(tiles) for r in range(8))
        res += encode_stream(data)
    return bytes(res)

def pixel(words, tile, x, y):
    w0 = words[tile * 16 + y]; w1 = words[tile * 16 + 8 + y]; b = 7 - x
    return ((w0 >> b) & 1) | ((w0 >> (8 + b)) & 1) << 1 | ((w1 >> b) & 1) << 2 | ((w1 >> (8 + b)) & 1) << 3
