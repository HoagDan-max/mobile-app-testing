from pathlib import Path
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

SCREENSHOT_DIR = Path(__file__).parent / "screenshots"
SCREENSHOT_DIR.mkdir(exist_ok=True)


def _create_driver(auto_grant_permissions: bool):
    """Khởi tạo UiAutomator2 driver với capability autoGrantPermissions (Mục 7.6)."""
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.app_package = "com.swaglabsmobileapp"
    options.app_activity = "com.swaglabsmobileapp.MainActivity"
    options.no_reset = False
    options.auto_grant_permissions = auto_grant_permissions
    return webdriver.Remote("http://127.0.0.1:4723", options=options)


@pytest.fixture
def driver_auto_grant(request):
    app_driver = _create_driver(auto_grant_permissions=True)
    yield app_driver
    try:
        app_driver.save_screenshot(str(SCREENSHOT_DIR / f"{request.node.name}.png"))
    finally:
        app_driver.quit()


@pytest.fixture
def driver_manual_permission(request):
    app_driver = _create_driver(auto_grant_permissions=False)
    yield app_driver
    try:
        app_driver.save_screenshot(str(SCREENSHOT_DIR / f"{request.node.name}.png"))
    finally:
        app_driver.quit()


def _login_and_open_menu(driver, wait: WebDriverWait):
    """Đăng nhập tài khoản chuẩn và mở thanh Menu bên trái."""
    wait.until(EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-Username"))).send_keys("standard_user")
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Password").send_keys("secret_sauce")
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-LOGIN").click()

    menu_btn = wait.until(EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-Menu")))
    menu_btn.click()


def _read_screen_coordinates(driver) -> tuple[str, str]:
    """Đọc giá trị Latitude và Longitude hiển thị trên màn GEO LOCATION bằng .text."""
    lat_els = driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-latitude")
    lon_els = driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-longitude")
    if lat_els and lon_els:
        return lat_els[0].text.strip(), lon_els[0].text.strip()

    texts = [
        el.text.strip()
        for el in driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
        if el.text and el.text.strip()
    ]
    lat_val, lon_val = "", ""
    for i, txt in enumerate(texts):
        if txt.startswith("Latitude") and i + 1 < len(texts):
            lat_val = texts[i + 1]
        elif txt.startswith("Longitude") and i + 1 < len(texts):
            lon_val = texts[i + 1]
    return lat_val, lon_val


def _set_and_wait_location(driver, wait: WebDriverWait, lat: float, lon: float, alt: float = 0.0):
    """Gửi tọa độ giả lập qua set_location và dùng WebDriverWait chờ driver.location cập nhật."""
    driver.set_location(lat, lon, alt)

    def _location_updated(d):
        loc = d.location
        if not loc or loc.get("latitude") is None or loc.get("longitude") is None:
            return False
        return abs(loc["latitude"] - lat) < 0.01 and abs(loc["longitude"] - lon) < 0.01

    wait.until(_location_updated)
    return driver.location


def test_geo_location_with_auto_grant_permissions(driver_auto_grant):
    """TC1: Bật autoGrantPermissions=True -> mở GEO LOCATION không hiện popup, set & kiểm tra tọa độ."""
    driver = driver_auto_grant
    wait = WebDriverWait(driver, 15)

    driver.set_location(37.4220, -122.0841, 0)

    _login_and_open_menu(driver, wait)
    wait.until(EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-GEO LOCATION"))).click()

    wait.until(
        EC.visibility_of_element_located(
            (AppiumBy.XPATH, '//android.widget.TextView[@text="GEO LOCATION"]')
        )
    )

    # Giả lập tọa độ Hà Nội (21.0285, 105.8542) và chờ driver.location cập nhật
    target_lat, target_lon, target_alt = 21.0285, 105.8542, 10.0
    current_loc = _set_and_wait_location(driver, wait, target_lat, target_lon, target_alt)
    assert abs(current_loc["latitude"] - target_lat) < 0.01
    assert abs(current_loc["longitude"] - target_lon) < 0.01

    # Chờ giao diện cập nhật và kiểm tra chuỗi .text hiển thị trên màn hình
    wait.until(
        lambda d: _read_screen_coordinates(d)[0].startswith("21.028")
        and _read_screen_coordinates(d)[1].startswith("105.854")
    )
    ui_lat, ui_lon = _read_screen_coordinates(driver)
    assert ui_lat.startswith("21.028"), f"UI Latitude không khớp: {ui_lat}"
    assert ui_lon.startswith("105.854"), f"UI Longitude không khớp: {ui_lon}"


def test_geo_location_with_permission_alert(driver_manual_permission):
    """TC2: Đặt autoGrantPermissions=False -> xử lý hộp thoại xin quyền bằng switch_to.alert."""
    driver = driver_manual_permission
    wait = WebDriverWait(driver, 15)

    driver.set_location(37.4220, -122.0841, 0)

    _login_and_open_menu(driver, wait)
    wait.until(EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-GEO LOCATION"))).click()

    wait.until(EC.alert_is_present())
    alert = driver.switch_to.alert
    assert alert.text, "Hộp thoại xin quyền phải có nội dung văn bản"
    alert.accept()

    wait.until(
        EC.visibility_of_element_located(
            (AppiumBy.XPATH, '//android.widget.TextView[@text="GEO LOCATION"]')
        )
    )

    # Đổi sang tọa độ Hải Phòng (20.8449, 106.6881) và chờ driver.location cập nhật
    target_lat, target_lon, target_alt = 20.8449, 106.6881, 5.0
    current_loc = _set_and_wait_location(driver, wait, target_lat, target_lon, target_alt)
    assert abs(current_loc["latitude"] - target_lat) < 0.01
    assert abs(current_loc["longitude"] - target_lon) < 0.01

    wait.until(
        lambda d: _read_screen_coordinates(d)[0].startswith("20.844")
        and _read_screen_coordinates(d)[1].startswith("106.688")
    )
    ui_lat, ui_lon = _read_screen_coordinates(driver)
    assert ui_lat.startswith("20.844"), f"UI Latitude không khớp: {ui_lat}"
    assert ui_lon.startswith("106.688"), f"UI Longitude không khớp: {ui_lon}"