import numpy as np
from .base import Stage, make_param, make_choice, to_uint8


class WhiteBalanceStage(Stage):
    name = "wb"
    label = "9. Баланс белого"

    def params(self):
        return [
            make_choice("mode", "Режим", ["Серый мир", "Ручной"], "Серый мир"),
            make_param("r_gain", "Усиление R (ручное)", 0.2, 4.0, 1.0, 0.05),
            make_param("b_gain", "Усиление B (ручное)", 0.2, 4.0, 1.0, 0.05),
        ]

    def process(self, ctx, p):
        rgb = ctx["rgb_dn"].astype(np.float64)
        mode = p.get("mode", "Серый мир")
        means = rgb.reshape(-1, 3).mean(axis=0)
        gray = means.mean()

        if mode == "Серый мир":
            gains = gray / np.maximum(means, 1e-9)
        else:
            gains = np.array([float(p["r_gain"]), 1.0, float(p["b_gain"])])

        balanced = rgb * gains[None, None, :]
        max_dn = ctx.get("max_dn", 4095)
        balanced = np.clip(balanced, 0, max_dn)
        ctx["rgb_dn"] = balanced

        preview = to_uint8(balanced / max_dn)
        metrics = {
            "Усиление R": round(float(gains[0]), 3),
            "Усиление G": round(float(gains[1]), 3),
            "Усиление B": round(float(gains[2]), 3),
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
