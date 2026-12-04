# Test cases Tuần 8 - Swag Labs Android

| Mã | Chức năng | Thao tác | Kết quả mong đợi |
| --- | --- | --- | --- |
| A1 | Drawing và hộp thoại quyền | Mở DRAWING, vẽ bằng chạm/kéo, chụp vùng vẽ và bấm SAVE. | Nếu quyền chưa cấp, hộp thoại Android xuất hiện; xác nhận thông báo lưu và vẫn ở trang vẽ. |
| A2 | Đăng xuất và ngoại lệ | Chọn LOGOUT, kiểm tra màn đăng nhập, tìm nút LOGOUT đã mất và chờ tối đa 20 giây. | Màn đăng nhập hiện ra; `NoSuchElementException` và `TimeoutException` được kiểm tra bằng `pytest.raises`. |
| A3 | Tổng kết đơn hàng | Thêm Backpack, nhập thông tin, kiểm tra giá bằng `Decimal`, cuộn và bấm FINISH. | Tổng tiền sản phẩm là `$29.99`, sau đó màn hình báo hoàn tất đơn hàng. |
| A4 | WebView trong ứng dụng | Mở WEBVIEW, vào Example Domain, đổi sang context WEBVIEW và mở liên kết bằng `By.LINK_TEXT`. | Tiêu đề trang hiển thị, liên kết mở được và có thể quay về native context. |

