import streamlit as st
from PIL import Image
import numpy as np
import cv2
import os
import base64
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from filters.cartoons import cartoons, load_cartoon_model
from filters.pencil_sketch import pencil_sketch
from filters.oil_painting import oil_painting

from database import register_user, login_user
MODEL_PATH = r"models/AnimeGANv2_Hayao.onnx"
session = load_cartoon_model(MODEL_PATH)

st.set_page_config(page_title="AI Cartoonify App", layout="wide")

def set_full_bg(image_path):
    if not os.path.exists(image_path):
        st.warning(f"Background image not found: {image_path}")
        return
    with open(image_path, "rb") as img_file:
        encoded = base64.b64encode(img_file.read()).decode()

    st.markdown(f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    header[data-testid="stHeader"], div[data-testid="stToolbar"] {{
        background: transparent !important; box-shadow: none !important;
    }}
    [data-testid="stSidebar"] {{
        background-image: url("data:image/png;base64,{encoded}"); background-size: cover;
    }}
    .block-container, div[data-testid="stVerticalBlock"], div[data-testid="stForm"],
    div[data-testid="stElementContainer"], div[data-testid="stBlock"] {{
        background: transparent !important; box-shadow: none !important; border: none !important;
    }}
    .stApp, .stApp * {{ color: black !important; }}
    div[data-baseweb="input"] > div > input,
    input[type="text"], input[type="password"] {{
        color: white !important; background: rgba(0,0,0,0) !important;
        border-radius: 12px !important; border: 2px solid white !important;
        padding: 12px !important; box-shadow: none !important; font-size: 16px !important;
    }}
    input::placeholder {{ color: #ffffffaa !important; }}
    div[data-baseweb="input"] input {{ caret-color: white !important; }}
    div[data-baseweb="select"] input {{
        background: transparent !important; border: none !important; color: black !important; caret-color: black !important;
    }}
    div[data-baseweb="select"] > div {{
        background: rgba(0,0,0,0.25) !important; border-radius: 12px !important; border: 1px solid black !important;
    }}
    div[data-testid="stFileUploader"] {{ background: transparent !important; }}
    button {{
        background: transparent !important; color: black !important;
        border-radius: 12px !important; padding: 10px 20px !important;
        border: 2px solid black !important; box-shadow: none !important;
    }}
    footer {{ visibility: hidden; }}
    #MainMenu {{ visibility: hidden; }}
    </style>
    """, unsafe_allow_html=True)

set_full_bg("D:\\CartoonifyImages\\bgimage.png")

if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "user" not in st.session_state: st.session_state.user = ""
if "page" not in st.session_state: st.session_state.page = "login"
if "gallery" not in st.session_state: st.session_state.gallery = []
if "show_gallery" not in st.session_state: st.session_state.show_gallery = False

def save_image(user, img):
    folder = os.path.join("gallery", user)
    os.makedirs(folder, exist_ok=True)
    img_count = len([f for f in os.listdir(folder) if f.endswith(".png")])
    filename = os.path.join(folder, f"img_{img_count+1}.png")
    cv2.imwrite(filename, img)
    st.session_state.gallery = load_gallery(user)

def load_gallery(user):
    folder = os.path.join("gallery", user)
    imgs = []
    if os.path.exists(folder):
        for f in os.listdir(folder):
            img = cv2.imread(os.path.join(folder, f))
            if img is not None:
                imgs.append(img)
    return imgs

def display_gallery():
    if st.session_state.show_gallery and st.session_state.gallery:
        st.markdown("---")
        st.subheader("📸 Your Gallery")
        cols = st.columns(3)
        for i, gallery_img in enumerate(st.session_state.gallery):
            with cols[i % 3]:
                st.image(gallery_img, use_container_width=True)

if st.session_state.logged_in:
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.user}")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.page = "login"
            st.session_state.show_gallery = False
        st.session_state.show_gallery = st.checkbox("📸 View Previous Images")
if st.session_state.page == "login" and not st.session_state.logged_in:
    st.markdown('<h1 style="color:black; text-align:center;">🎨 Cartoonify World</h1>', unsafe_allow_html=True)
    menu = st.sidebar.selectbox("Menu", ["Login", "Register"])

    if menu == "Login":
        st.markdown('<h3 style="color:black;">Login</h3>', unsafe_allow_html=True)
        u = st.text_input("Username", placeholder="Enter your username", key="login_username")
        p = st.text_input("Password", type="password", placeholder="Enter your password", key="login_password")
        if st.button("Login"):
            if login_user(u, p):
                st.session_state.logged_in = True
                st.session_state.user = u
                st.session_state.page = "welcome"
                st.session_state.gallery = load_gallery(u)
                st.success("Login successful ✅")
            else:
                st.error("Invalid credentials ❌")

    elif menu == "Register":
        st.markdown('<h3 style="color:black;">Create Account</h3>', unsafe_allow_html=True)
        u = st.text_input("New Username", placeholder="Enter new username", key="register_username")
        p = st.text_input("New Password", type="password", placeholder="Enter new password", key="register_password")
        if st.button("Register"):
            if register_user(u, p):
                os.makedirs(os.path.join("gallery", u), exist_ok=True)
                st.success("Registered ✅ Please Login")
            else:
                st.error("Username already exists ❌")

elif st.session_state.page == "welcome":
    st.markdown(f"""
    <div style='text-align:center; background:rgba(0,0,0,0); padding:30px; border-radius:16px'>
        <h1 style='color:black;'>Welcome, {st.session_state.user}! 🎉</h1>
        <p style='color:black;'>Convert your images into Cartoon, Pencil Sketch, or Oil Painting</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Go to Image Editor"):
        st.session_state.page = "editor"


    display_gallery()
elif st.session_state.page == "editor":
    st.header("🖼️ Image Editor")

    uploaded = st.file_uploader("Upload Image", ["jpg", "jpeg", "png"])
    option = st.selectbox("Select Filter", ["Select", "Pencil Sketch", "Cartoon", "Oil Painting"])

    if uploaded and option != "Select":
        img = np.array(Image.open(uploaded).convert("RGB"))
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        if option == "Pencil Sketch":
            result_rgb = pencil_sketch(img_bgr)
        elif option == "Cartoon":
            result_rgb = cartoons(img_bgr, session)
        elif option == "Oil Painting":
            brush_size = st.slider("Brush Size", 1, 15, 7)
            roughness = st.slider("Roughness", 1, 5, 1)
            result_rgb = oil_painting(img_bgr, brush_size, roughness)

        col1, col2 = st.columns(2)
        with col1:
            st.image(img, caption="Original Image", use_container_width=True)
        with col2:
            caption_text = f"Oil Painting (Brush: {brush_size}, Roughness: {roughness})" if option == "Oil Painting" else option
            st.image(result_rgb, caption=caption_text, use_container_width=True)

        buf = cv2.imencode(".png", cv2.cvtColor(result_rgb, cv2.COLOR_RGB2BGR))[1].tobytes()
        st.download_button("⬇️ Download", buf, "filtered_image.png", "image/png")
        if st.button("Add to Gallery"):
            save_image(st.session_state.user, cv2.cvtColor(result_rgb, cv2.COLOR_RGB2BGR))
            st.success("Image added to gallery ✅")

    display_gallery()
