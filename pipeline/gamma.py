import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .base import Stage, make_param, to_uint8


def srgb_encode(x):
    a = 0.055
    return np.where(x <= 0.0031308, 12.92 * x, (1.0 + a) * np.power(x, 1.0 / 2.4) - a)


class GammaStage(Stage):
    name = "gamma"
    label = "11. Гамма / тоновая кривая (sRGB)"

    def params(self):
        return [
            make_param("exposure", "Цифровая экспозиция, EV", -3.0, 3.0, 0.0, 0.1),
            make_param("gamma", "Доп. гамма", 0.5, 2.5, 1.0, 0.05),
        ]

    def process(self, ctx, p):
        lin = ctx["rgb_linear_out"].astype(np.float64)
        lin = lin * (2.0 ** float(p["exposure"]))
        lin = np.clip(lin, 0.0, 1.0)

        encoded = srgb_encode(lin)
        g = float(p["gamma"])
        if abs(g - 1.0) > 1e-6:
            encoded = np.power(np.clip(encoded, 0.0, 1.0), 1.0 / g)
        encoded = np.clip(encoded, 0.0, 1.0)

        ctx["output"] = to_uint8(encoded)

        xs = np.linspace(0.0, 1.0, 256)
        ys = srgb_encode(xs)
        fig, ax = plt.subplots(figsize=(4, 2.2))
        ax.plot(xs, ys, color="#e45756")
        ax.plot(xs, xs, "--", color="#999999")
        ax.set_xlabel("Линейный вход")
        ax.set_ylabel("Кодированный выход")
        ax.set_title("Тоновая кривая sRGB")
        fig.tight_layout()

        metrics = {
            "Цифровая экспозиция, EV": round(float(p["exposure"]), 2),
            "Средняя яркость вывода": round(float(encoded.mean()), 3),
        }
        return {"preview": ctx["output"], "metrics": metrics, "figures": [fig]}
