"""Leitor mínimo de GeoTIFF tiled+LZW sem rasterio/zarr/imagecodecs.
Decodifica LZW (TIFF early-change) em Python puro e monta janelas por tile.
Uso: from tiff_lzw_reader import TiffWin; tw = TiffWin(path); arr = tw.read(r0, r1, c0, c1)
"""
import numpy as np
import tifffile


def lzw_decode_tiff(data: bytes) -> bytes:
    CLEAR, EOI = 256, 257
    out = bytearray()
    dic = {i: bytes([i]) for i in range(256)}
    dict_len = 258
    width = 9
    bitbuf = 0
    bitcount = 0
    pos = 0
    n = len(data)
    prev = -1

    while True:
        while bitcount < width:
            if pos >= n:
                return bytes(out)
            bitbuf = (bitbuf << 8) | data[pos]
            pos += 1
            bitcount += 8
        code = (bitbuf >> (bitcount - width)) & ((1 << width) - 1)
        bitcount -= width

        if code == EOI:
            break
        if code == CLEAR:
            dic = {i: bytes([i]) for i in range(256)}
            dict_len = 258
            width = 9
            prev = -1
            continue

        if prev == -1:
            entry = dic.get(code)
            if entry is None:
                raise ValueError('LZW invalido')
        else:
            entry = dic.get(code)
            if entry is None:
                if code == dict_len:
                    entry = dic[prev] + dic[prev][:1]
                else:
                    raise ValueError('LZW invalido (code %d)' % code)
            dic[dict_len] = dic[prev] + entry[:1]
            dict_len += 1
            if dict_len == (1 << width) - 1 and width < 12:
                width += 1
        out += entry
        prev = code
    return bytes(out)


class TiffWin:
    def __init__(self, path):
        self.path = path
        with tifffile.TiffFile(path) as tf:
            p = tf.pages[0]
            sh = p.shape
            if len(sh) == 2:
                self.H, self.W = sh
                self.B = 1
            else:
                self.H, self.W, self.B = sh
            self.tile_h = 256
            self.tile_w = 256
            self.ntiles_row = (self.H + self.tile_h - 1) // self.tile_h
            self.ntiles_col = (self.W + self.tile_w - 1) // self.tile_w
            self.offsets = np.array(p.dataoffsets, dtype=np.int64)
            self.counts = np.array(p.databytecounts, dtype=np.int64)
            assert len(self.offsets) == self.ntiles_row * self.ntiles_col, \
                f'tiles {len(self.offsets)} != {self.ntiles_row}x{self.ntiles_col}'
            self.spp = p.samplesperpixel
            self._f = open(path, 'rb')
            # checagem: 1 tile decodifica no tamanho certo?
            t0 = self._tile(0, 0)
            assert t0.size == self.tile_h * self.tile_w * self.spp, t0.size

    def _tile(self, tr, tc):
        i = tr * self.ntiles_col + tc
        self._f.seek(int(self.offsets[i]))
        raw = self._f.read(int(self.counts[i]))
        dec = lzw_decode_tiff(raw)
        return np.frombuffer(dec, dtype=np.int8)

    def read(self, r0, r1, c0, c1):
        """retorna array (r1-r0, c1-c0, B) int8"""
        tr0, tr1 = r0 // self.tile_h, (r1 - 1) // self.tile_h
        tc0, tc1 = c0 // self.tile_w, (c1 - 1) // self.tile_w
        out = np.zeros((r1 - r0, c1 - c0, self.spp), dtype=np.int8)
        for tr in range(tr0, tr1 + 1):
            for tc in range(tc0, tc1 + 1):
                tile = self._tile(tr, tc).reshape(self.tile_h, self.tile_w, self.spp)
                R0, C0 = tr * self.tile_h, tc * self.tile_w
                rr0, rr1 = max(r0, R0), min(r1, R0 + self.tile_h)
                cc0, cc1 = max(c0, C0), min(c1, C0 + self.tile_w)
                if rr1 <= rr0 or cc1 <= cc0:
                    continue
                out[rr0 - r0:rr1 - r0, cc0 - c0:cc1 - c0] = \
                    tile[rr0 - R0:rr1 - R0, cc0 - C0:cc1 - C0]
        return out

    def close(self):
        self._f.close()


if __name__ == '__main__':
    import sys, time
    t = TiffWin(sys.argv[1])
    print('H,W,B:', t.H, t.W, t.B, '| tiles:', t.ntiles_row, 'x', t.ntiles_col)
    t0 = time.time()
    arr = t.read(10000, 11000, 10000, 11000)
    print('janela 1000x1000:', arr.shape, '| tempo %.1f s' % (time.time() - t0))
    u, c = np.unique(arr[:, :, 0], return_counts=True)
    print('banda 1 top:', sorted(zip(u.tolist(), c.tolist()), key=lambda x: -x[1])[:10])
