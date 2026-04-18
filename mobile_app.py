import flet as ft
import requests
import base64


def main(page: ft.Page):
    # Cấu hình giao diện Mobile
    page.title = "Plant Doctor Mobile"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    page.scroll = "auto"
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Thành phần hiển thị kết quả
    status_text = ft.Text("Chưa có dữ liệu", size=24, weight="bold", color=ft.colors.GREEN_800)
    ratio_text = ft.Text("", size=18, color=ft.colors.GREY_700)
    advice_text = ft.Text("", size=16, italic=True, text_align="center")

    img_preview = ft.Image(
        src="https://cdn-icons-png.flaticon.com/512/628/628283.png",
        width=200,
        height=200,
        fit=ft.ImageFit.CONTAIN,
    )

    def on_result(status, ratio):
        status_text.value = f"Kết quả: {status}"
        ratio_text.value = f"Mức độ ảnh hưởng: {ratio}%"

        # Lời khuyên thông minh
        if "Đạm" in status:
            advice_text.value = "💡 Khuyên dùng: Bổ sung phân Urê hoặc NPK 30-10-10 ngay."
        elif "Kali" in status:
            advice_text.value = "💡 Khuyên dùng: Bón phân Kali trắng để phục hồi mép lá."
        elif "Khỏe" in status:
            advice_text.value = "🌟 Tuyệt vời! Cây đang rất tốt."
        else:
            advice_text.value = "💡 Khuyên dùng: Theo dõi thêm và đảm bảo đủ ánh sáng."

        page.update()

    def upload_click(e: ft.FilePickerResultEvent):
        if e.files:
            file = e.files[0]
            # Hiển thị ảnh vừa chọn (giả lập)
            img_preview.src_base64 = base64.b64encode(open(file.path, "rb").read()).decode("utf-8")

            try:
                # Gửi ảnh tới Backend (Lưu ý: Backend của bạn phải đang chạy)
                with open(file.path, "rb") as f:
                    res = requests.post("http://127.0.0.1:8000/predict", files={"file": f})
                    data = res.json()
                    on_result(data['status'], data['ratio'])
            except:
                status_text.value = "Lỗi kết nối Server!"
                page.update()

    file_picker = ft.FilePicker(on_result=upload_click)
    page.overlay.append(file_picker)

    # Giao diện chính
    page.add(
        ft.Container(
            content=ft.Column([
                ft.Text("PLANT DOCTOR AI", size=30, weight="bold", color=ft.colors.GREEN_700),
                ft.Text("Chẩn đoán sức khỏe cây trồng CLC", size=14),
                ft.Divider(height=30),
                img_preview,
                ft.ElevatedButton(
                    "CHỌN ẢNH TỪ THƯ VIỆN",
                    icon=ft.icons.IMAGE_SEARCH,
                    on_click=lambda _: file_picker.pick_files(),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
                    width=300,
                    height=50,
                ),
                ft.Divider(height=30),
                status_text,
                ratio_text,
                ft.Container(advice_text, padding=10, bgcolor=ft.colors.GREEN_50, border_radius=10),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=20,
        )
    )


ft.app(target=main)