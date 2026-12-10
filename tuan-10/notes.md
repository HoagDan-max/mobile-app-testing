# Ghi chu Tuan 10

- Fixture module duoc parametrize theo hai AVD: Pixel 5 Android 12 (1080x2340) va Small Phone Android 17 (720x1280); can mo ca hai emulator truoc khi chay.
- Swag Labs can duoc cai tren tung emulator. Fixture dung `udid` de Appium ket noi dung thiet bi va `platformVersion` de chi ro Android version.
- A1 tam thoi bo qua khoa portrait cua app trong Android. App Swag Labs van tu ve man hinh dang nhap khi xoay landscape, nen test chi kiem tra huong/kich thuoc va chup man hinh; sau do tra ve portrait va khoi phuc cai dat.
- AVD Android 17 hien mot cua so huong dan windowing mot lan sau khi xoay; test dong no truoc khi tiep tuc.
- A2 dung `background_app(-1)` de dua app xuong nen, `query_app_state` de kiem tra, sau do `activate_app` mo lai.
- A3 mo ABOUT se chuyen sang Chrome tren emulator nay; test dung BACK va `activate_app` de ve app.
