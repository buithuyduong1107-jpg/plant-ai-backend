from fastapi import FastAPI, UploadFile, File
import uvicorn
import numpy as np
import cv2
import os

app = FastAPI()


def identify_plant_health(img):
    if img is None:
        return "Lỗi đọc ảnh", 0

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    total_pix = img.shape[0] * img.shape[1]

    # Định nghĩa các ngưỡng màu chuẩn hơn
    mask_n = cv2.inRange(hsv, np.array([20, 100, 100]), np.array([32, 255, 255]))
    mask_k = cv2.inRange(hsv, np.array([10, 50, 20]), np.array([20, 255, 150]))
    mask_p = cv2.inRange(hsv, np.array([130, 50, 50]), np.array([170, 255, 255]))
    mask_g = cv2.inRange(hsv, np.array([35, 40, 40]), np.array([85, 255, 255]))

    n_val, k_val, p_val, g_val = [cv2.countNonZero(m) for m in [mask_n, mask_k, mask_p, mask_g]]

    # Nếu ảnh quá tối hoặc không có màu lá (dưới 1% diện tích)
    if (n_val + k_val + p_val + g_val) < (total_pix * 0.01):
        return "Không nhận diện được lá", 0

    issues = {"Thiếu Đạm (N)": n_val, "Thiếu Kali (K)": k_val, "Thiếu Lân (P)": p_val}
    top_issue = max(issues, key=issues.get)

    # Nếu vùng bệnh đủ lớn (> 1000 pixel) thì mới báo bệnh
    if issues[top_issue] > 1000:
        ratio = round((issues[top_issue] / (g_val + issues[top_issue] + 1)) * 100, 2)
        return top_issue, ratio

    return "Cây Khỏe Mạnh", 0


@app.post("/predict")
async def predict_api(file: UploadFile = File(...)):
    try:
        data = await file.read()
        nparr = np.frombuffer(data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        status, ratio = identify_plant_health(img)
        return {"status": status, "ratio": ratio}
    except Exception as e:
        return {"status": f"Lỗi: {str(e)}", "ratio": 0}


@app.get("/")
def home():
    return {"message": "Server Plant Doctor đang chạy!"}


if __name__ == "__main__":
    # Quan trọng: Chỉnh host thành 0.0.0.0 để chạy trên Cloud
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)