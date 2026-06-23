import numpy as np


class Stage:
    name = "stage"
    label = "Stage"

    def params(self):
        return []

    def process(self, ctx, p):
        return {}


def make_param(key, label, lo, hi, default, step, kind="float"):
    return {
        "key": key,
        "label": label,
        "min": lo,
        "max": hi,
        "default": default,
        "step": step,
        "kind": kind,
    }


def make_choice(key, label, options, default):
    return {
        "key": key,
        "label": label,
        "options": options,
        "default": default,
        "kind": "choice",
    }


def to_uint8(img):
    img = np.clip(img, 0.0, 1.0)
    return (img * 255.0 + 0.5).astype(np.uint8)


def normalize_view(img):
    img = np.asarray(img, dtype=np.float64)
    lo = float(np.min(img))
    hi = float(np.max(img))
    if hi - lo < 1e-12:
        return np.zeros_like(img)
    return (img - lo) / (hi - lo)
