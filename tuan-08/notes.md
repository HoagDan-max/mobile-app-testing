# Ghi chú Tuần 8

- A1 dùng `ActionBuilder`, `PointerInput` và `mobile: dragGesture` để vẽ; lưu ảnh vùng vẽ, hộp thoại quyền (nếu hiện) và thông báo lưu. Sau đó quay lại PRODUCTS trước A2.
- A2 dùng `pytest.raises` để kiểm tra ngoại lệ khi tìm nút đăng xuất không còn và khi explicit wait hết thời gian.
- A3 dùng `find_elements` lấy giá, `Decimal` tính tổng, `WebDriverWait` đợi chuyển màn hình và `mobile: scrollGesture` cuộn phần tổng kết.
- A4 đổi giữa `NATIVE_APP` và `WEBVIEW`, mở Example Domain rồi tìm liên kết theo `By.LINK_TEXT`.
- Appium cần bật `uiautomator2:chromedriver_autodownload` để tự tải ChromeDriver phù hợp với WebView của emulator.
- Tắt thời gian đợi UI idle của UiAutomator2 để accessibility tree của React Native được cập nhật ổn định hơn.
- Các test dùng chung một phiên Appium, hook pytest lưu ảnh cuối mỗi test và thêm ảnh `_failed` nếu lỗi. Ảnh nằm trong `anh/`.

