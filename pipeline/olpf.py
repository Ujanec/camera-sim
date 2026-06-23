import numpy as np
from scipy.ndimage import gaussian_filter
from .base import Stage, make_param, to_uint8


class OlpfStage(Stage):
    name = "olpf"
    label = "3. Оптический НЧ-фильтр (OLPF)"

    def params(self):
        return [
            make_param("strength", "Сила фильтра (σ, px)", 0.0, 1.5, 0.4, 0.05),
        ]

    def process(self, ctx, p):
        img = ctx["rgb"]
        sigma = float(p["strength"])
        if sigma > 0.01:
            for ch in range(3):
                img[..., ch] = gaussian_filter(img[..., ch], sigma)
        ctx["rgb"] = img
        view = img / max(img.max(), 1e-9)
        preview = to_uint8(view)
        metrics = {"σ OLPF, px": round(sigma, 3)}
        return {"preview": preview, "metrics": metrics, "figures": []}
