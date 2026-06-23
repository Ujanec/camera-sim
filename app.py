import numpy as np
import streamlit as st
from PIL import Image

from pipeline import build_pipeline, run_pipeline


def srgb_to_linear(x):
    a = 0.055
    return np.where(x <= 0.04045, x / 12.92, ((x + a) / (1.0 + a)) ** 2.4)


def load_upload(file, size):
    img = Image.open(file).convert("RGB")
    img = img.resize((size, size))
    arr = np.asarray(img, dtype=np.float64) / 255.0
    return srgb_to_linear(arr)


def widget_for(stage_name, param):
    key = f"{stage_name}_{param['key']}"
    if param.get("kind") == "choice":
        return st.selectbox(param["label"], param["options"],
                            index=param["options"].index(param["default"]), key=key)
    return st.slider(param["label"], float(param["min"]), float(param["max"]),
                     float(param["default"]), float(param["step"]), key=key)


def main():
    st.set_page_config(page_title="Симулятор камеры", layout="wide")
    st.title("Симулятор формирования цифрового изображения")
    st.caption("Интерактивная модель полного тракта камеры: сцена → объектив → сенсор → ISP")

    stages = build_pipeline()

    st.sidebar.header("Параметры")
    size = st.sidebar.select_slider("Разрешение, px", options=[160, 240, 320, 400], value=320)
    uploaded = st.sidebar.file_uploader("Своя сцена (опц.)", type=["png", "jpg", "jpeg"])

    params = {}
    for stage in stages:
        plist = stage.params()
        if not plist:
            continue
        with st.sidebar.expander(stage.label, expanded=(stage.name in ("lens", "sensor"))):
            sp = {}
            for param in plist:
                sp[param["key"]] = widget_for(stage.name, param)
            params[stage.name] = sp

    ctx = {"size": size}
    if uploaded is not None:
        ctx["upload"] = load_upload(uploaded, size)

    results = run_pipeline(stages, params, ctx)

    final = ctx.get("output")
    left, right = st.columns(2)
    with left:
        st.subheader("Исходная сцена")
        st.image(results[0][1]["preview"], use_container_width=True)
    with right:
        st.subheader("Итоговое изображение")
        if final is not None:
            st.image(final, use_container_width=True)

    st.divider()
    st.subheader("Промежуточные этапы")
    for stage, diag in results:
        with st.expander(stage.label, expanded=False):
            cols = st.columns([2, 3])
            with cols[0]:
                if diag.get("preview") is not None:
                    st.image(diag["preview"], use_container_width=True)
            with cols[1]:
                metrics = diag.get("metrics", {})
                if metrics:
                    st.table({"Параметр": list(metrics.keys()),
                              "Значение": list(metrics.values())})
                for fig in diag.get("figures", []):
                    st.pyplot(fig)


if __name__ == "__main__":
    main()
