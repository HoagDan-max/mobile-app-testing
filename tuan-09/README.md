# Tuan 9 - Appium

## Dieu kien chay

- Android Emulator dang chay va hien trong `adb devices`.
- Appium Server dang chay tai `http://127.0.0.1:4723`, co UiAutomator2.
- Da cai Sauce Labs Sample App 2.7.1 tren emulator.
- Da cai thu vien tu thu muc goc bang `python -m pip install -r requirements.txt`.

Chay tu thu muc goc:

```powershell
python -m pytest -v tuan-09/test_app.py
```

Thoi gian cho UI toi da 30 giay. Anh cuoi moi bai duoc luu trong `tuan-09/anh/`.

## Noi dung

- **A1:** Them Backpack vao gio, mo YOUR CART va kiem tra ten san pham.
- **A2:** Dang nhap bang `problem_user`, cuon danh sach, mo chi tiet san pham va chup anh.
- **A3:** Mo GEO LOCATION, dat vi tri gia lap bang `set_location` va chup anh.
- **A4:** Dung phim TAB, ENTER, BACK va ban phim ao trong luong dang nhap/checkout.
