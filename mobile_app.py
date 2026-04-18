import flet as ft
import requests
import base64
import urllib3
import asyncio

# 1. Tắt cảnh báo SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 2. Link Cloud của Thùy Dương
RENDER_URL = "https://plant-ai-backend-kcup.onrender.com/predict"


async def main(page: ft.Page):
    page.title = "Plant Doctor Mobile"
    page.theme_mode = "light"
    page.padding = 20
    page.horizontal_alignment = "center"
    page.scroll = "auto"

    # Giao diện hiển thị
    status_text = ft.Text("Sẵn sàng phân tích", size=24, weight="bold", color="green800")
    ratio_text = ft.Text("", size=18, color="grey700")
    advice_text = ft.Text("", size=16, italic=True, text_align="center")
    loading_ring = ft.ProgressRing(visible=False, width=40, height=40)

    img_preview = ft.Image(
        src="https://cdn-icons-png.flaticon.com/512/628/628283.png",
        width=250,
        height=250,
        fit="contain"
    )

    async def on_result_handler(status, ratio):
        status_text.value = f"Kết quả: {status}"
        ratio_text.value = f"Mức độ ảnh hưởng: {ratio}%"

        if "Đạm" in status:
            advice_text.value = "💡 Khuyên dùng: Bổ sung phân Urê hoặc NPK 30-10-10 ngay."
        elif "Kali" in status:
            advice_text.value = "💡 Khuyên dùng: Bón phân Kali trắng để phục hồi mép lá."
        elif "Khỏe" in status:
            advice_text.value = "🌟 Tuyệt vời! Cây đang phát triển rất tốt."
        else:
            advice_text.value = "💡 Khuyên dùng: Theo dõi thêm và đảm bảo đủ ánh sáng."

        loading_ring.visible = False
        await page.update()

    async def upload_click(e: ft.FilePickerResultEvent):
        if e.files:
            file = e.files[0]
            loading_ring.visible = True
            status_text.value = "Đang phân tích..."
            await page.update()

            try:
                # Đọc file (requests chạy đồng bộ nhưng đặt trong async vẫn ok)
                with open(file.path, "rb") as f:
                    file_bytes = f.read()

                img_preview.src_base64 = base64.b64encode(file_bytes).decode("utf-8")
                await page.update()

                # Gửi ảnh lên Render
                res = requests.post(
                    RENDER_URL,
                    files={"file": ("image.jpg", file_bytes, "image/jpeg")},
                    timeout=60,
                    verify=False
                )

                if res.status_code == 200:
                    data = res.json()
                    await on_result_handler(data.get('status', 'N/A'), data.get('ratio', 0))
                else:
                    status_text.value = f"Lỗi Server: {res.status_code}"
                    loading_ring.visible = False
            except Exception as ex:
                status_text.value = "Lỗi kết nối!"
                loading_ring.visible = False
                print(f"Lỗi: {ex}")

            await page.update()

    # Khởi tạo FilePicker
    file_picker = ft.FilePicker()
    file_picker.on_result = upload_click
    page.overlay.append(file_picker)

    # --- SỬA LỖI TẠI ĐÂY: KHÔNG dùng await cho page.add() ---
    page.add(
        ft.Column([
            ft.Text("PLANT DOCTOR AI", size=32, weight="bold", color="green700"),
            ft.Container(img_preview, border_radius=15, padding=10),
            ft.FilledButton(
                "CHỌN ẢNH LÁ CÂY",
                icon="camera_alt",
                on_click=lambda _: file_picker.pick_files()
            ),
            loading_ring,
            status_text,
            ratio_text,
            ft.Container(
                content=advice_text,
                padding=15,
                bgcolor="green50",
                border_radius=10,
                width=350
            ),
        ], horizontal_alignment="center")
    )

    # Chỉ dùng await cho update()
    await page.update()


if __name__ == "__main__":
    ft.app(main)