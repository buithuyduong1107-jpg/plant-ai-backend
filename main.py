import streamlit as st
import requests

st.set_page_config(page_title="Plant Care Pro", layout="wide")

st.title("🔬 Hệ Thống Chẩn Đoán Dinh Dưỡng Thực Vật")
st.sidebar.header("Hướng dẫn")
st.sidebar.info("Chụp ảnh lá rõ nét trên nền trắng để đạt độ chính xác cao nhất.")

col1, col2 = st.columns(2)

with col1:
    img_file = st.camera_input("Quét lá cây") or st.file_uploader("Tải ảnh", type=["jpg", "png"])

with col2:
    if img_file:
        st.image(img_file, caption="Ảnh phân tích")
        if st.button("🚀 Bắt đầu Chẩn đoán"):
            try:
                # Gửi tới đúng địa chỉ /predict
                res = requests.post("http://127.0.0.1:8000/predict", files={"file": img_file.getvalue()})
                data = res.json()

                st.subheader(f"Kết quả: {data['status']}")
                st.metric("Mức độ thiếu hụt", f"{data['ratio']}%")

                st.divider()
                st.subheader("📋 Lời khuyên xử lý:")
                if "Thiếu Đạm" in data['status']:
                    st.warning("Bổ sung ngay phân Urê hoặc NPK 30-10-10. Tưới đủ nước để phân tan nhanh.")
                elif "Thiếu Kali" in data['status']:
                    st.warning("Bổ sung Kali trắng hoặc tro bếp. Giúp cây cứng cáp và chịu hạn tốt hơn.")
                elif "Thiếu Lân" in data['status']:
                    st.warning("Bón phân Super Lân. Kiểm tra lại độ pH của đất (tránh đất quá chua).")
                else:
                    st.success("Cây đang hấp thụ dinh dưỡng tốt. Duy trì chế độ chăm sóc hiện tại.")
            except:
                st.error("Lỗi: Không kết nối được với Backend. Hãy chạy 'python backend.py' trước!")