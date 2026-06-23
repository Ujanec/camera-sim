import numpy as np
from .base import Stage, make_param, to_uint8, normalize_view


class GainStage(Stage):
    name = "gain"
    label = "6. Аналоговое усиление (ISO)"

    def params(self):
        return [
            make_param("iso", "ISO", 50.0, 25600.0, 100.0, 50.0),
        ]

    def process(self, ctx, p):
        electrons = ctx["electrons"]
        iso = float(p["iso"])
        analog_gain = iso / 100.0
        amplified = electrons * analog_gain
        ctx["amplified"] = amplified
        ctx["analog_gain"] = analog_gain
        preview = to_uint8(normalize_view(amplified))
        metrics = {
            "ISO": int(iso),
            "Аналог. усиление, x": round(analog_gain, 3),
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
