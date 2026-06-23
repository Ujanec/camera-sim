import numpy as np
from .base import Stage, make_param, to_uint8


class AdcStage(Stage):
    name = "adc"
    label = "7. АЦП (квантование)"

    def params(self):
        return [
            make_param("bits", "Разрядность АЦП, бит", 6.0, 16.0, 12.0, 1.0),
        ]

    def process(self, ctx, p):
        amplified = ctx["amplified"]
        full_well = ctx.get("full_well", 20000.0)
        analog_gain = ctx.get("analog_gain", 1.0)
        bits = int(p["bits"])
        max_dn = (2 ** bits) - 1

        conversion = full_well / max_dn
        dn = np.round(amplified / conversion)
        dn = np.clip(dn, 0, max_dn)

        ctx["dn_mosaic"] = dn
        ctx["max_dn"] = max_dn
        ctx["adc_bits"] = bits

        step_e = conversion / max(analog_gain, 1e-9)
        q_noise = step_e / np.sqrt(12.0)

        preview = to_uint8(dn / max_dn)
        metrics = {
            "Уровней АЦП": max_dn + 1,
            "e- на отсчёт": round(conversion, 3),
            "Шум квантования, e-": round(q_noise, 3),
            "Среднее DN": round(float(dn.mean()), 1),
        }
        return {"preview": preview, "metrics": metrics, "figures": []}
