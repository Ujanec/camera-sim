import numpy as np
from .base import Stage, make_choice, to_uint8, normalize_view


def bayer_masks(h, w, pattern):
    r = np.zeros((h, w), dtype=bool)
    g = np.zeros((h, w), dtype=bool)
    b = np.zeros((h, w), dtype=bool)
    order = {
        "RGGB": ((0, 0), (0, 1), (1, 0), (1, 1)),
        "BGGR": ((1, 1), (0, 1), (1, 0), (0, 0)),
        "GRBG": ((0, 1), (0, 0), (1, 1), (1, 0)),
        "GBRG": ((1, 0), (0, 0), (1, 1), (0, 1)),
    }[pattern]
    (ry, rx), (g1y, g1x), (g2y, g2x), (by, bx) = order
    r[ry::2, rx::2] = True
    g[g1y::2, g1x::2] = True
    g[g2y::2, g2x::2] = True
    b[by::2, bx::2] = True
    return r, g, b


class CfaStage(Stage):
    name = "cfa"
    label = "4. Цветовой фильтр Байера (CFA)"

    def params(self):
        return [
            make_choice("pattern", "Шаблон Байера",
                        ["RGGB", "BGGR", "GRBG", "GBRG"], "RGGB"),
        ]

    def process(self, ctx, p):
        img = ctx["rgb"]
        h, w = img.shape[:2]
        pattern = p.get("pattern", "RGGB")
        r, g, b = bayer_masks(h, w, pattern)
        mosaic = np.zeros((h, w), dtype=np.float64)
        mosaic[r] = img[..., 0][r]
        mosaic[g] = img[..., 1][g]
        mosaic[b] = img[..., 2][b]
        ctx["mosaic"] = mosaic
        ctx["bayer_pattern"] = pattern
        ctx["bayer_masks"] = (r, g, b)
        preview = to_uint8(normalize_view(mosaic))
        metrics = {
            "Шаблон": pattern,
            "Доля R-пикселей": round(float(r.mean()), 3),
            "Доля G-пикселей": round(float(g.mean()), 3),
            "Доля B-пикселей": round(float(b.mean()), 3),
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
