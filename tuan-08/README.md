# Tuần 8 - Appium: Drawing, đăng xuất, checkout và WebView

## Điều kiện chạy

- Android Emulator đang chạy và xuất hiện trong `adb devices`.
- Appium Server chạy tại `http://127.0.0.1:4723`, đã cài UiAutomator2. Để tự tải ChromeDriver phù hợp cho A4, khởi động server bằng:

```powershell
appium --address 127.0.0.1 --port 4723 --allow-insecure uiautomator2:chromedriver_autodownload
```

- Đã cài Sauce Labs Sample App 2.7.1 (`com.swaglabsmobileapp`).
- Đã cài thư viện từ thư mục gốc: `python -m pip install -r requirements.txt`.
- Emulator có kết nối Internet để mở trang thử nghiệm trong WebView.
- Các thao tác chờ UI dùng tối đa 30 giây để phù hợp với emulator chạy chậm.

Chạy từ thư mục gốc:

```powershell
python -m pytest -v tuan-08/test_app.py
```

Các bài dùng chung một phiên Appium trong lần chạy; hook pytest lưu ảnh cuối từng test vào `tuan-08/anh/`. A1, A3 và A4 lưu thêm ảnh màn hình cụ thể cho hộp thoại quyền, checkout và WebView. Nếu test bị lỗi, hook lưu thêm ảnh có hậu tố `_failed`.

## Nội dung

- **A1:** Vào DRAWING, vẽ một nét bằng thao tác chạm, chụp ảnh vùng vẽ và xử lý hộp thoại quyền khi lưu lần đầu.
- **A2:** Đăng xuất, kiểm tra màn hình đăng nhập và dùng `pytest.raises` kiểm tra phần tử đăng xuất không còn; explicit wait 20 giây minh họa `TimeoutException`.
- **A3:** Checkout sản phẩm, lấy giá bằng `find_elements`, cộng tiền với `Decimal`, cuộn trang tổng kết và hoàn tất đơn.
- **A4:** Mở WebView, chuyển từ native sang web context, vào Example Domain và mở liên kết bằng `By.LINK_TEXT`.

Khi thao tác chuyển màn hình, explicit wait bỏ qua `StaleElementReferenceException` tạm thời. ADB emulator và Appium Server cần được mở trước khi chạy.
