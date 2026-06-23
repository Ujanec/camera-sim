import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from .base import Stage, make_param, to_uint8


N_REF = 2.8
T_REF = 1.0 / 100.0
LAMBDA_MM = 550e-6


def exposure_factor(n_value, shutter, brightness):
    aperture_term = (N_REF / max(n_value, 1e-6)) ** 2
    time_term = shutter / T_REF
    return brightness * aperture_term * time_term


def coc_sigma_px(f_mm, n_value, focus_mm, subject_mm, pitch_um):
    aperture_d = f_mm / max(n_value, 1e-6)
    denom = subject_mm * (focus_mm - f_mm)
    if abs(denom) < 1e-9:
        return 0.0
    c_mm = abs(aperture_d * f_mm * (subject_mm - focus_mm) / denom)
    pitch_mm = pitch_um / 1000.0
    c_px = c_mm / pitch_mm
    return c_px / 2.0


def diffraction_sigma_px(n_value, pitch_um):
    pitch_mm = pitch_um / 1000.0
    airy_radius_mm = 1.22 * LAMBDA_MM * n_value
    r_px = airy_radius_mm / pitch_mm
    return r_px / 2.0


def apply_vignetting(img, strength, f_mm, pitch_um):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    pitch_mm = pitch_um / 1000.0
    rx = (xx - cx) * pitch_mm
    ry = (yy - cy) * pitch_mm
    r = np.sqrt(rx ** 2 + ry ** 2)
    theta = np.arctan2(r, f_mm)
    falloff = np.cos(theta) ** 4
    mask = 1.0 - strength * (1.0 - falloff)
    return img * mask[..., None], mask


def apply_distortion(img, k1):
    if abs(k1) < 1e-9:
        return img
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    norm = max(cx, cy)
    nx = (xx - cx) / norm
    ny = (yy - cy) / norm
    r2 = nx ** 2 + ny ** 2
    factor = 1.0 + k1 * r2
    sx = cx + nx * factor * norm
    sy = cy + ny * factor * norm
    out = np.zeros_like(img)
    for ch in range(img.shape[2]):
        out[..., ch] = map_coordinates(
            img[..., ch], [sy, sx], order=1, mode="nearest"
        )
    return out


class LensStage(Stage):
    name = "lens"
    label = "2. Объектив"

    def params(self):
        return [
            make_param("focal", "Фокусное расстояние f, мм", 4.0, 200.0, 35.0, 1.0),
            make_param("fnumber", "Диафрагма N (f/число)", 1.2, 22.0, 4.0, 0.1),
            make_param("shutter", "Выдержка, с", 0.001, 0.5, 0.01, 0.001),
            make_param("focus", "Дистанция фокусировки, мм", 100.0, 20000.0, 2000.0, 50.0),
            make_param("subject", "Дистанция объекта, мм", 100.0, 20000.0, 2000.0, 50.0),
            make_param("pitch", "Шаг пикселя, мкм", 0.8, 8.0, 2.0, 0.1),
            make_param("vignette", "Сила виньетирования", 0.0, 1.0, 0.4, 0.05),
            make_param("k1", "Коэф. дисторсии k1", -0.4, 0.4, 0.0, 0.01),
        ]

    def process(self, ctx, p):
        img = ctx["rgb"]
        f_mm = float(p["focal"])
        n_value = float(p["fnumber"])
        shutter = float(p["shutter"])
        focus = float(p["focus"])
        subject = float(p["subject"])
        pitch = float(p["pitch"])

        ev = exposure_factor(n_value, shutter, ctx.get("scene_scale", 1.0))
        img = img * ev

        img = apply_distortion(img, float(p["k1"]))
        img, vmask = apply_vignetting(img, float(p["vignette"]), f_mm, pitch)

        s_defocus = coc_sigma_px(f_mm, n_value, focus, subject, pitch)
        s_diff = diffraction_sigma_px(n_value, pitch)
        s_total = float(np.sqrt(s_defocus ** 2 + s_diff ** 2))
        if s_total > 0.05:
            for ch in range(3):
                img[..., ch] = gaussian_filter(img[..., ch], s_total)

        img = np.clip(img, 0.0, None)
        ctx["rgb"] = img
        ctx["t"] = shutter
        ctx["pitch_um"] = pitch

        view = img / max(img.max(), 1e-9)
        preview = to_uint8(view)
        metrics = {
            "Экспозиция (отн.)": round(ev, 3),
            "σ расфокус, px": round(s_defocus, 3),
            "σ дифракция, px": round(s_diff, 3),
            "σ суммарное, px": round(s_total, 3),
            "Мин. яркость виньет.": round(float(vmask.min()), 3),
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
