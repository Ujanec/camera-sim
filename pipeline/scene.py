import numpy as np
from .base import Stage, make_param, to_uint8


PATCHES = [
    (115, 82, 68), (194, 150, 130), (98, 122, 157), (87, 108, 67),
    (133, 128, 177), (103, 189, 170), (214, 126, 44), (80, 91, 166),
    (193, 90, 99), (94, 60, 108), (157, 188, 64), (224, 163, 46),
    (56, 61, 150), (70, 148, 73), (175, 54, 60), (231, 199, 31),
    (187, 86, 149), (8, 133, 161), (243, 243, 242), (200, 200, 200),
    (160, 160, 160), (122, 122, 121), (85, 85, 85), (52, 52, 52),
]


def srgb_to_linear(x):
    a = 0.055
    return np.where(x <= 0.04045, x / 12.92, ((x + a) / (1.0 + a)) ** 2.4)


def build_chart(h, w):
    img = np.zeros((h, w, 3), dtype=np.float64)
    rows, cols = 4, 6
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            srgb = np.array(PATCHES[idx], dtype=np.float64) / 255.0
            lin = srgb_to_linear(srgb)
            y0 = int(r * h / rows)
            y1 = int((r + 1) * h / rows)
            x0 = int(c * w / cols)
            x1 = int((c + 1) * w / cols)
            img[y0:y1, x0:x1, :] = lin
    return img


def build_zoneplate(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    cy, cx = h / 2.0, w / 2.0
    r2 = (yy - cy) ** 2 + (xx - cx) ** 2
    k = 0.0016
    v = 0.5 + 0.5 * np.cos(k * r2)
    return np.stack([v, v, v], axis=2)


def build_edge(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    diag = (xx + 0.18 * yy)
    edge = (diag > (0.5 * w)).astype(np.float64)
    return np.stack([edge, edge, edge], axis=2)


def build_scene(h, w):
    img = np.zeros((h, w, 3), dtype=np.float64)
    top = build_chart(h // 2, w)
    img[0:h // 2, :, :] = top
    half = w // 2
    img[h // 2:, 0:half, :] = build_zoneplate(h - h // 2, half)
    img[h // 2:, half:, :] = build_edge(h - h // 2, w - half)
    return img


class SceneStage(Stage):
    name = "scene"
    label = "1. Сцена (радиантность)"

    def params(self):
        return [
            make_param("brightness", "Яркость сцены (отн.)", 0.05, 4.0, 1.0, 0.05),
        ]

    def process(self, ctx, p):
        size = ctx.get("size", 320)
        upload = ctx.get("upload", None)
        if upload is not None:
            scene = upload.astype(np.float64)
        else:
            scene = build_scene(size, size)
        scene = scene * float(p.get("brightness", 1.0))
        ctx["rgb"] = scene
        ctx["scene_rgb"] = scene.copy()
        preview = to_uint8(scene / max(scene.max(), 1e-9))
        metrics = {
            "Размер, px": f"{scene.shape[1]}x{scene.shape[0]}",
            "Средняя радиантность": round(float(scene.mean()), 4),
            "Макс. радиантность": round(float(scene.max()), 4),
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
