import re
from decimal import Decimal
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
	NoSuchElementException,
	StaleElementReferenceException,
	TimeoutException,
)
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.actions.interaction import POINTER_TOUCH
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


APPIUM_SERVER_URL = "http://127.0.0.1:4723"
PACKAGE_NAME = "com.swaglabsmobileapp"
ACTIVITY_NAME = "com.swaglabsmobileapp.SplashActivity"
SCREENSHOT_DIR = Path(__file__).parent / "anh"
WAIT_SECONDS = 30
PRODUCTS = (AppiumBy.ACCESSIBILITY_ID, "test-Item title")


def _login(driver):
	wait = WebDriverWait(
		driver,
		WAIT_SECONDS,
		ignored_exceptions=(StaleElementReferenceException,),
	)
	username = wait.until(
		EC.presence_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Username")
		)
	)
	username.send_keys("standard_user")
	password = wait.until(
		EC.presence_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Password")
		)
	)
	password.send_keys("secret_sauce")
	submitted = False

	def submit_login(current):
		nonlocal submitted
		if current.find_elements(*PRODUCTS):
			return True
		if submitted:
			return False
		current.find_element(
			AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"
		).click()
		submitted = True
		return False

	wait.until(submit_login)
	wait.until(EC.visibility_of_element_located(PRODUCTS))


@pytest.fixture(scope="module")
def driver():
	options = UiAutomator2Options()
	options.load_capabilities(
		{
			"platformName": "Android",
			"automationName": "UiAutomator2",
			"deviceName": "Android Emulator",
			"appPackage": PACKAGE_NAME,
			"appActivity": ACTIVITY_NAME,
			"appWaitDuration": 30000,
			"noReset": False,
		}
	)

	SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
	app_driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
	try:
		app_driver.update_settings({"waitForIdleTimeout": 0})
		_login(app_driver)
		yield app_driver
	finally:
		app_driver.quit()


def _open_menu_item(driver, name):
	wait = WebDriverWait(
		driver,
		WAIT_SECONDS,
		ignored_exceptions=(StaleElementReferenceException,),
	)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Menu").click()
	wait.until(
		EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, f"test-{name}"))
	).click()
	return wait


def test_drawing_touch_and_save_permission_dialog(driver):
	wait = _open_menu_item(driver, "DRAWING")
	drawing_page = wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-DRAWING-SCREEN")
		)
	)
	assert drawing_page.is_displayed()
	bounds = drawing_page.rect
	assert driver.save_screenshot(
		str(SCREENSHOT_DIR / "drawing_screen.png")
	)

	finger = PointerInput(POINTER_TOUCH, "finger")
	actions = ActionBuilder(driver, mouse=finger)
	actions.pointer_action.move_to_location(
		bounds["x"] + bounds["width"] // 4,
		bounds["y"] + 450,
	)
	actions.pointer_action.pointer_down()
	actions.pointer_action.move_to_location(
		bounds["x"] + bounds["width"] * 3 // 4,
		bounds["y"] + 650,
	)
	actions.pointer_action.pointer_up()
	actions.perform()
	driver.execute_script(
		"mobile: dragGesture",
		{
			"startX": bounds["x"] + bounds["width"] // 5,
			"startY": bounds["y"] + 850,
			"endX": bounds["x"] + bounds["width"] * 4 // 5,
			"endY": bounds["y"] + 1050,
		},
	)
	assert drawing_page.screenshot(
		str(SCREENSHOT_DIR / "drawing.png")
	)

	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-SAVE").click()
	permission_button = driver.find_elements(
		AppiumBy.ID,
		"com.android.permissioncontroller:id/permission_allow_button",
	)
	if permission_button:
		permission_message = driver.find_element(
			AppiumBy.ID,
			"com.android.permissioncontroller:id/permission_message",
		)
		assert "access photos, media, and files" in permission_message.text
		assert driver.save_screenshot(
			str(SCREENSHOT_DIR / "drawing_permission_dialog.png")
		)
		permission_button[0].click()
		wait.until(
			EC.invisibility_of_element_located(
				(
					AppiumBy.ID,
					"com.android.permissioncontroller:id/permission_allow_button",
				)
			)
		)
	alert = wait.until(EC.alert_is_present())
	if "Drawing saved successfully" not in alert.text:
		assert "access photos, media, and files" in alert.text
		assert driver.save_screenshot(
		str(SCREENSHOT_DIR / "drawing_permission_dialog.png")
		)
		alert.accept()
		alert = wait.until(EC.alert_is_present())
	assert "Drawing saved successfully" in alert.text
	assert driver.save_screenshot(
		str(SCREENSHOT_DIR / "drawing_saved_alert.png")
	)
	alert.accept()
	drawing_page = wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-DRAWING-SCREEN")
		)
	)
	assert drawing_page.is_displayed()
	_open_menu_item(driver, "ALL ITEMS")
	WebDriverWait(driver, WAIT_SECONDS).until(
		EC.visibility_of_element_located(PRODUCTS)
	)


def test_logout_and_element_exceptions(driver):
	wait = _open_menu_item(driver, "LOGOUT")
	logout = (AppiumBy.ACCESSIBILITY_ID, "test-LOGOUT")
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Username")
		)
	)
	wait.until(EC.invisibility_of_element_located(logout))
	with pytest.raises(NoSuchElementException):
		driver.find_element(*logout)
	with pytest.raises(TimeoutException):
		WebDriverWait(driver, 20).until(
			EC.presence_of_element_located(logout)
		)


def _checkout_to_overview(driver):
	wait = WebDriverWait(driver, WAIT_SECONDS)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART").click()
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Cart").click()
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Cart Content")
		)
	)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-CHECKOUT").click()
	for accessibility_id, value in (
		("test-First Name", "An"),
		("test-Last Name", "Nguyen"),
		("test-Zip/Postal Code", "700000"),
	):
		field = wait.until(
			EC.visibility_of_element_located(
				(AppiumBy.ACCESSIBILITY_ID, accessibility_id)
			)
		)
		field.send_keys(value)
	if driver.is_keyboard_shown():
		driver.hide_keyboard()
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-CONTINUE").click()
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.XPATH, '//*[@text="CHECKOUT: OVERVIEW"]')
		)
	)
	return wait


def test_checkout_overview_and_finish_order(driver):
	_login(driver)
	wait = _checkout_to_overview(driver)
	prices = driver.find_elements(
		AppiumBy.ACCESSIBILITY_ID, "test-Price"
	)
	assert prices
	price_amounts = []
	for price in prices:
		price_text = price.find_element(
			By.CLASS_NAME, "android.widget.TextView"
		).text
		match = re.search(r"\d+\.\d{2}", price_text)
		assert match, f"Unexpected price text: {price_text!r}"
		price_amounts.append(Decimal(match.group()))
	subtotal = sum(price_amounts, start=Decimal("0.00"))
	assert subtotal == Decimal("29.99")
	assert f"Item total: ${subtotal}" in driver.page_source
	driver.execute_script(
		"mobile: scrollGesture",
		{
			"left": 0,
			"top": 200,
			"width": driver.get_window_size()["width"],
			"height": driver.get_window_size()["height"] - 400,
			"direction": "down",
			"percent": 0.6,
		},
	)
	tax_text = driver.find_element(
		AppiumBy.XPATH, '//*[contains(@text, "Tax:")]'
	).text
	total_text = driver.find_element(
		AppiumBy.XPATH, '//*[contains(@text, "Total:")]'
	).text
	tax = Decimal(tax_text.rsplit("$", 1)[1].strip())
	total = Decimal(total_text.rsplit("$", 1)[1].strip())
	assert subtotal + tax == total
	assert driver.save_screenshot(
		str(SCREENSHOT_DIR / "checkout_overview.png")
	)
	finish = wait.until(
		EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-FINISH"))
	)
	finish.click()
	complete = wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.XPATH, '//*[@text="CHECKOUT: COMPLETE!"]')
		)
	)
	assert complete.is_displayed()
	assert "THANK YOU FOR YOU ORDER" in driver.page_source
	assert driver.save_screenshot(
		str(SCREENSHOT_DIR / "checkout_complete.png")
	)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-BACK HOME").click()
	wait.until(EC.visibility_of_element_located(PRODUCTS))


def test_webview_switch_context_and_open_link(driver):
	wait = _open_menu_item(driver, "WEBVIEW")
	url_field = wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.CLASS_NAME, "android.widget.EditText")
		)
	)
	url = "https://www.example.com"
	url_field.send_keys(url)
	wait.until(lambda current: url_field.text == url)
	if driver.is_keyboard_shown():
		driver.hide_keyboard()
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-GO TO SITE").click()

	webview_context = wait.until(
		lambda current: next(
			(context for context in current.contexts if context.startswith("WEBVIEW")),
			False,
		)
	)
	driver.switch_to.context(webview_context)
	wait.until(lambda current: "example.com" in current.current_url)
	assert driver.title == "Example Domain"

	link = wait.until(
		EC.element_to_be_clickable((By.LINK_TEXT, "Learn more"))
	)
	link.click()
	wait.until(lambda current: "iana.org" in current.current_url.lower())
	assert driver.save_screenshot(
		str(SCREENSHOT_DIR / "webview_link.png")
	)

	driver.switch_to.context("NATIVE_APP")
	assert driver.current_context == "NATIVE_APP"
	assert driver.find_element(
		AppiumBy.ACCESSIBILITY_ID, "test-Menu"
	).is_displayed()
