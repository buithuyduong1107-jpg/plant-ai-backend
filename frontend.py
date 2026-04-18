# main.py
import streamlit as st
import requests
from PIL import Image
import io

st.set_page_config(page_title="Chẩn đoán Bệnh Cây Trồng", layout="centered")

st.title("🌿 Hệ thống Chẩn đoán Bệnh qua Lá")
st.write("Tải lên ảnh lá cây để hệ thống phân tích tình trạng sức khỏe.")

# Widget tải ảnh
uploaded_file = st.file_uploader("Chọn một ảnh lá...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Hiển thị ảnh đã tải
    image = Image.open(uploaded_file)
    st.image(image, caption='Ảnh đã tải lên', use_column_width=True)

    if st.button("Bắt đầu Chẩn đoán"):
        with st.spinner('Đang phân tích màu sắc và cấu trúc lá...'):
            # Gửi ảnh sang Backend API
            files = {"file": uploaded_file.getvalue()}
            try:
                response = requests.post("http://localhost:8000/predict", files=files)
                result = response.json()

                if result["status"] == "success":
                    st.success(f"Kết quả: **{result['label']}**")
                    st.info(f"Độ tin cậy: {result['confidence'] * 100:.2f}%")

                    # Thêm lời khuyên dựa trên nhãn
                    if "Vàng Lá" in result['label']:
                        st.warning("Lời khuyên: Cây có thể thiếu Nitơ hoặc thừa nước. Hãy kiểm tra lại độ ẩm đất.")
                else:
                    st.error("Không thể chẩn đoán ảnh này.")
            except Exception as e:
                st.error(f"Lỗi kết nối Server: {e}")

st.sidebar.markdown("---")
st.sidebar.write("💡 **Lưu ý:** Chụp ảnh rõ nét, đủ ánh sáng để có kết quả chính xác nhất.")