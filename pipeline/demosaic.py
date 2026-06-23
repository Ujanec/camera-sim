import numpy as np
from scipy.ndimage import convolve
from .base import Stage, to_uint8


def interp_green(mosaic, g_mask):
    kernel = np.array([[0, 1, 0], [1, 4, 1], [0, 1, 0]], dtype=np.float64) / 4.0
    known = mosaic * g_mask
    weight = convolve(g_mask.astype(np.float64), kernel, mode="mirror")
    summed = convolve(known, kernel, mode="mirror")
    out = np.where(g_mask, mosaic, summed / np.maximum(weight, 1e-9))
    return out


def interp_color(mosaic, c_mask):
    kernel = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], dtype=np.float64) / 4.0
    known = mosaic * c_mask
    weight = convolve(c_mask.astype(np.float64), kernel, mode="mirror")
    summed = convolve(known, kernel, mode="mirror")
    out = np.where(c_mask, mosaic, summed / np.maximum(weight, 1e-9))
    return out


class DemosaicStage(Stage):
    name = "demosaic"
    label = "8. Дебайеризация"

    def params(self):
        return []

    def process(self, ctx, p):
        dn = ctx["dn_mosaic"]
        r_mask, g_mask, b_mask = ctx["bayer_masks"]
        max_dn = ctx.get("max_dn", 4095)

        red = interp_color(dn, r_mask)
        green = interp_green(dn, g_mask)
        blue = interp_color(dn, b_mask)

        rgb = np.stack([red, green, blue], axis=2)
        rgb = np.clip(rgb, 0, max_dn)
        ctx["rgb_dn"] = rgb

        preview = to_uint8(rgb / max_dn)
        metrics = {
            "Каналов восстановлено": 3,
            "Макс. DN": max_dn,
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
