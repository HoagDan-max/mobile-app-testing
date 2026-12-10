# Tuan 10 - Appium

## Chuan bi

- Mo hai Android Emulator: `Pixel_5` (Android 12) va `Tuan10_Small_API37` (Android 17, man hinh nho).
- Cai Swag Labs Sample App tren ca hai emulator.
- Appium Server dang chay tai `http://127.0.0.1:4723` va co UiAutomator2.
- Neu chua mo AVD, chay moi lenh trong mot cua so PowerShell rieng:

```powershell
& "$env:LOCALAPPDATA\Android\Sdk\emulator\emulator.exe" -avd Pixel_5 -port 5554
& "$env:LOCALAPPDATA\Android\Sdk\emulator\emulator.exe" -avd Tuan10_Small_API37 -port 5556
```

- Kiem tra ca hai thiet bi hien `device`:

```powershell
adb devices -l
```

Chay tu thu muc goc:

```powershell
python -m pytest -v tuan-10/test_app.py
```

Moi bai test chay tren ca hai AVD. Thoi gian cho giao dien toi da 30 giay. Anh cho A1 va A2 duoc luu trong `tuan-10/anh/` theo ten AVD.

## Noi dung

- **A1:** Kiem tra PRODUCTS/chi tiet o portrait va xoay emulator sang landscape. App khoa portrait nen quay ve man hinh dang nhap; test ghi lai hanh vi nay va khoi phuc portrait.
- **A2:** Dua app vao nen, kiem tra trang thai, mo lai app va mo thanh thong bao.
- **A3:** Mo ABOUT de chuyen sang Chrome, kiem tra app/activity hien tai va quay lai Swag Labs.
- **A4:** Chay cung bo test tren Pixel 5 Android 12 va Small Phone Android 17 bang fixture parametrize, `udid`, `avd` va `platformVersion`.
