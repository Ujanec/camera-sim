import numpy as np
from .base import Stage, make_param, to_uint8


BASE_CCM = np.array([
    [1.40, -0.30, -0.10],
    [-0.25, 1.55, -0.30],
    [-0.10, -0.45, 1.55],
], dtype=np.float64)


class CcmStage(Stage):
    name = "ccm"
    label = "10. Цветокоррекционная матрица"

    def params(self):
        return [
            make_param("strength", "Сила коррекции", 0.0, 1.0, 1.0, 0.05),
        ]

    def process(self, ctx, p):
        rgb = ctx["rgb_dn"].astype(np.float64)
        max_dn = ctx.get("max_dn", 4095)
        norm = rgb / max_dn

        s = float(p["strength"])
        identity = np.eye(3)
        matrix = identity * (1.0 - s) + BASE_CCM * s

        flat = norm.reshape(-1, 3)
        corrected = flat @ matrix.T
        corrected = corrected.reshape(norm.shape)
        corrected = np.clip(corrected, 0.0, 1.0)

        ctx["rgb_linear_out"] = corrected
        preview = to_uint8(corrected)
        metrics = {
            "Сила CCM": round(s, 2),
            "Сумма строки 1": round(float(matrix[0].sum()), 3),
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
