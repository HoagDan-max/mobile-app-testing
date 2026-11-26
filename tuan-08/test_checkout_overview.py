from decimal import Decimal
from pathlib import Path
import re
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

SCREENSHOT_DIR = Path(__file__).parent / "screenshots"
SCREENSHOT_DIR.mkdir(exist_ok=True)


@pytest.fixture
def driver(request):
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.app_package = "com.swaglabsmobileapp"
    options.app_activity = "com.swaglabsmobileapp.MainActivity"
    options.no_reset = False

    app_driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    yield app_driver

    try:
        app_driver.save_screenshot(str(SCREENSHOT_DIR / f"{request.node.name}.png"))
    finally:
        app_driver.quit()


def _parse_money(raw_text: str) -> Decimal:
    """Trích xuất giá trị số từ chuỗi tiền tệ (VD: 'Item total: $39.98' -> Decimal('39.98'))."""
    match = re.search(r"\d+(?:\.\d+)?", raw_text)
    if not match:
        raise ValueError(f"Không tìm thấy số tiền trong chuỗi: {raw_text}")
    return Decimal(match.group(0))


def _scroll_down(driver) -> bool:
    """Cuộn xuống bằng mobile: scrollGesture (Mục 8.3 Scroll). Trả về True nếu còn cuộn được."""
    size = driver.get_window_size()
    return bool(
        driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": int(size["width"] * 0.1),
                "top": int(size["height"] * 0.2),
                "width": int(size["width"] * 0.8),
                "height": int(size["height"] * 0.6),
                "direction": "down",
                "percent": 0.75,
            },
        )
    )


def _scroll_until_found(driver, by, locator, max_swipes: int = 5):
    """Cuộn xuống bằng mobile: scrollGesture kết hợp find_elements đến khi phần tử hiển thị."""
    for _ in range(max_swipes):
        elements = driver.find_elements(by, locator)
        if elements and elements[0].is_displayed():
            return elements[0]
        if not _scroll_down(driver):
            break
    return WebDriverWait(driver, 5).until(EC.visibility_of_element_located((by, locator)))


def _collect_visible_items(driver) -> dict[str, Decimal]:
    """Đọc {tên_sản_phẩm: đơn_giá} của các thẻ test-Item hiển thị đầy đủ tiêu đề."""
    collected = {}
    item_cards = driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-Item")
    for card in item_cards:
        desc_nodes = card.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-Description")
        price_nodes = card.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-Price")
        if not desc_nodes or not price_nodes:
            continue

        title_views = desc_nodes[0].find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
        price_views = price_nodes[0].find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")

        if len(title_views) >= 2 and price_views:
            title = title_views[0].text.strip()
            price = _parse_money(price_views[0].text)
            collected[title] = price
    return collected


def _go_to_checkout_overview(driver, wait: WebDriverWait):
    """Tiền điều kiện: Đăng nhập, thêm 2 sản phẩm và qua màn CHECKOUT: INFORMATION."""
    # 1. Đăng nhập
    wait.until(EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-Username"))).send_keys("standard_user")
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Password").send_keys("secret_sauce")
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-LOGIN").click()

    # 2. Thêm 2 sản phẩm đầu tiên vào giỏ
    add_buttons = wait.until(
        EC.presence_of_all_elements_located((AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART"))
    )
    add_buttons[0].click()
    driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART")[0].click()

    # 3. Vào giỏ hàng -> cuộn tìm nút CHECKOUT -> bấm CHECKOUT
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Cart").click()
    wait.until(
        EC.visibility_of_element_located(
            (AppiumBy.XPATH, '//android.widget.TextView[@text="YOUR CART"]')
        )
    )
    _scroll_until_found(driver, AppiumBy.ACCESSIBILITY_ID, "test-CHECKOUT").click()

    # 4. Nhập thông tin thanh toán -> CONTINUE
    wait.until(EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-First Name"))).send_keys("Dan")
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Last Name").send_keys("Pham")
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Zip/Postal Code").send_keys("100000")
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-CONTINUE").click()

    # 5. Chờ tiêu đề CHECKOUT: OVERVIEW hiển thị
    wait.until(
        EC.visibility_of_element_located(
            (AppiumBy.XPATH, '//android.widget.TextView[@text="CHECKOUT: OVERVIEW"]')
        )
    )


def test_checkout_overview_total_and_finish(driver):
    wait = WebDriverWait(driver, 15)
    _go_to_checkout_overview(driver, wait)

    # Thu thập giá các sản phẩm trước và sau khi cuộn
    items = _collect_visible_items(driver)
    _scroll_down(driver)
    items.update(_collect_visible_items(driver))

    assert len(items) == 2, f"Kỳ vọng 2 sản phẩm nhưng đọc được {len(items)}: {items}"
    expected_item_total = sum(items.values(), Decimal("0.00"))

    item_total_el = wait.until(
        EC.visibility_of_element_located(
            (AppiumBy.XPATH, '//android.widget.TextView[starts-with(@text, "Item total:")]')
        )
    )
    tax_el = driver.find_element(
        AppiumBy.XPATH, '//android.widget.TextView[starts-with(@text, "Tax:")]'
    )
    total_el = driver.find_element(
        AppiumBy.XPATH, '//android.widget.TextView[starts-with(@text, "Total:")]'
    )

    actual_item_total = _parse_money(item_total_el.text)
    actual_tax = _parse_money(tax_el.text)
    actual_total = _parse_money(total_el.text)

    # Đối chiếu phép tính bằng Decimal
    assert actual_item_total == expected_item_total, (
        f"Sai Item total: hiển thị {actual_item_total}, tính được {expected_item_total}"
    )
    assert actual_item_total + actual_tax == actual_total, (
        f"Sai Total: {actual_item_total} + {actual_tax} != {actual_total}"
    )

    # Cuộn xuống đáy trang cho đến khi thấy nút FINISH rồi bấm hoàn tất
    finish_btn = _scroll_until_found(driver, AppiumBy.ACCESSIBILITY_ID, "test-FINISH")
    finish_btn.click()

    complete_header = wait.until(
        EC.visibility_of_element_located(
            (AppiumBy.XPATH, '//android.widget.TextView[@text="CHECKOUT: COMPLETE!"]')
        )
    )
    assert complete_header.is_displayed()