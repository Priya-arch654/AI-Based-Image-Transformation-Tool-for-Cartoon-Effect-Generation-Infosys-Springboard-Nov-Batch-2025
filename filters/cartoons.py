import cv2
import numpy as np
import onnxruntime as ort
import streamlit as st

def load_cartoon_model(model_path):
    try:
        session = ort.InferenceSession(model_path)
        return session
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None
def cartoons(image, session):
    if session is None:
        st.warning("Cartoon model not loaded.")
        return image
    img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(img_rgb, (256, 256)).astype(np.float32)
    resized = resized / 127.5 - 1
    input_blob = np.expand_dims(resized, axis=0).astype(np.float32)
    try:
        input_name = session.get_inputs()[0].name
        output = session.run(None, {input_name: input_blob})[0][0]

        output = ((output + 1) * 127.5).clip(0, 255).astype(np.uint8)
        output = cv2.resize(output, (image.shape[1], image.shape[0]))

    except Exception as e:
        st.error(f"Model error: {e}")
        return image
    return output
