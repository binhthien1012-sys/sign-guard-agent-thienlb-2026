import streamlit as st
import cv2
import numpy as np
from PIL import Image

st.set_page_config(page_title="Trợ lý soát hồ sơ", layout="wide")
st.title("📝 Trợ lý AI soát Hồ sơ (SignGuard)")
st.write("Tải lên ảnh hồ sơ để kiểm tra sự hiện diện của con dấu đỏ.")

uploaded_file = st.file_uploader("Chọn ảnh hồ sơ...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Đọc ảnh
    image = Image.open(uploaded_file)
    img_bgr = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    col1, col2 = st.columns(2)
    with col1:
        st.image(image, caption="Ảnh gốc", use_column_width=True)
        
    # Xử lý tìm con dấu đỏ
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    m1 = cv2.inRange(hsv, (0, 70, 50), (10, 255, 255))
    m2 = cv2.inRange(hsv, (170, 70, 50), (180, 255, 255))
    mask = cv2.morphologyEx(m1 | m2, cv2.MORPH_CLOSE, np.ones((7,7), np.uint8))
    
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    page_area = img_bgr.shape[0] * img_bgr.shape[1]
    stamps = [c for c in cnts if cv2.contourArea(c) / page_area >= 0.005]
    
    # Vẽ khung đỏ quanh con dấu tìm thấy
    img_result = img_bgr.copy()
    for c in stamps:
        x, y, w, h = cv2.boundingRect(c)
        cv2.rectangle(img_result, (x, y), (x+w, y+h), (0, 255, 0), 3)
        
    with col2:
        st.image(cv2.cvtColor(img_result, cv2.COLOR_BGR2RGB), caption="Kết quả nhận diện", use_column_width=True)
        
    if len(stamps) > 0:
        st.success(f"✅ Phát hiện {len(stamps)} con dấu trên trang này.")
    else:
        st.error("❌ Không tìm thấy con dấu. Hồ sơ có thể bị thiếu!")