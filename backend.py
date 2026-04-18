from fastapi import FastAPI, UploadFile, File
import uvicorn
import numpy as np
import cv2

app = FastAPI()


def identify_plant_health(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    total_pix = img.shape[0] * img.shape[1]

    # 1. Vùng màu Vàng (Thiếu Đạm/Nitrogen)
    mask_n = cv2.inRange(hsv, np.array([20, 100, 100]), np.array([32, 255, 255]))
    # 2. Vùng màu Nâu/Cháy (Thiếu Kali/Potassium)
    mask_k = cv2.inRange(hsv, np.array([10, 50, 20]), np.array([20, 255, 150]))
    # 3. Vùng màu Tím/Đỏ hoặc Nhạt (Thiếu Lân hoặc Vi lượng)
    mask_p = cv2.inRange(hsv, np.array([130, 50, 50]), np.array([170, 255, 255]))
    # 4. Vùng màu Xanh (Khỏe mạnh)
    mask_g = cv2.inRange(hsv, np.array([35, 40, 40]), np.array([85, 255, 255]))

    n_val, k_val, p_val, g_val = [cv2.countNonZero(m) for m in [mask_n, mask_k, mask_p, mask_g]]

    if (n_val + k_val + p_val + g_val) < (total_pix * 0.01):
        return "Không nhận diện được lá", 0

    # Xác định vấn đề lớn nhất
    issues = {"Thiếu Đạm (N)": n_val, "Thiếu Kali (K)": k_val, "Thiếu Lân (P)": p_val}
    top_issue = max(issues, key=issues.get)

    if issues[top_issue] > 1000:
        ratio = round((issues[top_issue] / (g_val + issues[top_issue] + 1)) * 100, 2)
        return top_issue, ratio
    return "Cây Khỏe Mạnh", 0


@app.post("/predict")  # ĐỊA CHỈ NÀY PHẢI KHỚP VỚI MAIN.PY
async def predict_api(file: UploadFile = File(...)):
    try:
        data = await file.read()
        nparr = np.frombuffer(data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        status, ratio = identify_plant_health(img)
        return {"status": status, "ratio": ratio}
    except Exception as e:
        return {"status": f"Lỗi: {str(e)}", "ratio": 0}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)