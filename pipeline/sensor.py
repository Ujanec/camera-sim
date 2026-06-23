import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .base import Stage, make_param, to_uint8, normalize_view


class SensorStage(Stage):
    name = "sensor"
    label = "5. Сенсор (фотоны и шумы)"

    def params(self):
        return [
            make_param("photon_scale", "Фотонов при радиантности 1.0", 200.0, 60000.0, 12000.0, 100.0),
            make_param("qe", "Квантовая эффективность QE", 0.05, 1.0, 0.6, 0.01),
            make_param("full_well", "Полная ёмкость ячейки, e-", 1000.0, 100000.0, 20000.0, 500.0),
            make_param("dark_current", "Темновой ток, e-/с", 0.0, 500.0, 5.0, 1.0),
            make_param("read_noise", "Шум считывания, e-", 0.0, 50.0, 3.0, 0.5),
            make_param("seed", "Зерно ГСЧ", 0.0, 9999.0, 13.0, 1.0),
        ]

    def process(self, ctx, p):
        mosaic = ctx["mosaic"]
        t = ctx.get("t", 0.01)
        rng = np.random.default_rng(int(p["seed"]))

        photons = mosaic * float(p["photon_scale"])
        electrons_mean = photons * float(p["qe"])
        shot = rng.poisson(np.clip(electrons_mean, 0, None)).astype(np.float64)

        dark_mean = float(p["dark_current"]) * t
        dark = rng.poisson(np.full(mosaic.shape, dark_mean)).astype(np.float64)

        read = rng.normal(0.0, float(p["read_noise"]), size=mosaic.shape)

        signal = shot + dark + read
        full_well = float(p["full_well"])
        signal = np.clip(signal, 0.0, full_well)

        ctx["electrons"] = signal
        ctx["full_well"] = full_well

        mean_e = float(signal.mean())
        noise_e = float(np.std(shot + dark + read - electrons_mean - dark_mean)) if mean_e > 0 else 0.0
        snr = mean_e / noise_e if noise_e > 1e-9 else 0.0

        fig, ax = plt.subplots(figsize=(4, 2.2))
        ax.hist(signal.ravel(), bins=60, color="#4c78a8")
        ax.set_xlabel("Электроны, e-")
        ax.set_ylabel("Число пикселей")
        ax.set_title("Гистограмма заряда")
        fig.tight_layout()

        preview = to_uint8(normalize_view(signal))
        metrics = {
            "Среднее, e-": round(mean_e, 1),
            "Среднее фотонов": round(float(photons.mean()), 1),
            "SNR (≈)": round(snr, 1),
            "Насыщенных пикселей, %": round(float((signal >= full_well - 1e-6).mean() * 100), 2),
            "Тёмновой сигнал, e-": round(dark_mean, 2),
        }
        return {"preview": preview, "metrics": metrics, "figures": [fig]}
