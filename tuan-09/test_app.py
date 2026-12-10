from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.extensions.android.nativekey import AndroidKey
from selenium.common.exceptions import (
	StaleElementReferenceException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


APPIUM_SERVER_URL = "http://127.0.0.1:4723"
PACKAGE_NAME = "com.swaglabsmobileapp"
ACTIVITY_NAME = "com.swaglabsmobileapp.SplashActivity"
SCREENSHOT_DIR = Path(__file__).parent / "anh"
WAIT_SECONDS = 30
PRODUCTS = (AppiumBy.ACCESSIBILITY_ID, "test-Item title")
LOGIN = (AppiumBy.ACCESSIBILITY_ID, "test-Username")


def _wait(driver):
	return WebDriverWait(
		driver,
		WAIT_SECONDS,
		ignored_exceptions=(StaleElementReferenceException,),
	)


def _login(driver, username="standard_user"):
	wait = _wait(driver)
	username_field = wait.until(EC.visibility_of_element_located(LOGIN))
	username_field.send_keys(username)
	password_field = driver.find_element(
		AppiumBy.ACCESSIBILITY_ID, "test-Password"
	)
	password_field.send_keys("secret_sauce")
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-LOGIN").click()
	wait.until(EC.visibility_of_element_located(PRODUCTS))


def _logout(driver):
	wait = _wait(driver)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Menu").click()
	wait.until(
		EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-LOGOUT"))
	).click()
	wait.until(EC.visibility_of_element_located(LOGIN))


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
			"autoGrantPermissions": True,
		}
	)
	SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
	app_driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
	try:
		app_driver.update_settings({"waitForIdleTimeout": 0})
		if not app_driver.find_elements(*PRODUCTS):
			_login(app_driver)
		yield app_driver
	finally:
		app_driver.quit()


def test_cart_screen(driver):
	wait = _wait(driver)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Cart").click()
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Cart Content")
		)
	)
	while driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-REMOVE"):
		driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-REMOVE").click()
	driver.back()
	wait.until(EC.visibility_of_element_located(PRODUCTS))

	wait.until(
		EC.element_to_be_clickable(
			(AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART")
		)
	).click()
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Cart").click()
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Cart Content")
		)
	)

	item_names = [
		item.find_element(By.XPATH, ".//android.widget.TextView").text
		for item in driver.find_elements(
			AppiumBy.ACCESSIBILITY_ID, "test-Description"
		)
	]
	assert len(item_names) == 1
	assert "Sauce Labs Backpack" in item_names
	assert driver.save_screenshot(str(SCREENSHOT_DIR / "cart.png"))

	while driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-REMOVE"):
		driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-REMOVE").click()
	driver.back()
	wait.until(EC.visibility_of_element_located(PRODUCTS))


def test_problem_user_product_screen(driver):
	_logout(driver)
	_login(driver, "problem_user")

	driver.execute_script(
		"mobile: scrollGesture",
		{
			"left": 0,
			"top": 300,
			"width": driver.get_window_size()["width"],
			"height": driver.get_window_size()["height"] - 500,
			"direction": "down",
			"percent": 0.5,
		},
	)
	product = _wait(driver).until(
		EC.visibility_of_element_located(
			(AppiumBy.XPATH, '//*[@text="Sauce Labs Bolt T-Shirt"]')
		)
	)
	assert product.text == "Sauce Labs Bolt T-Shirt"
	product.click()

	detail = _wait(driver).until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Inventory item page")
		)
	)
	assert detail.get_attribute("contentDescription") == (
		"test-Inventory item page"
	)
	assert detail.screenshot(str(SCREENSHOT_DIR / "problem_user_product.png"))
	driver.back()
	_wait(driver).until(EC.visibility_of_element_located(PRODUCTS))


def test_geo_location(driver):
	_logout(driver)
	_login(driver)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Menu").click()
	_wait(driver).until(
		EC.element_to_be_clickable(
			(AppiumBy.ACCESSIBILITY_ID, "test-GEO LOCATION")
		)
	).click()

	wait = _wait(driver)
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-GEO LOCATION-SCREEN")
		)
	)
	driver.set_location(10.8231, 106.6297, 0)
	wait.until(
		lambda current: any(
			element.text == "10.8231"
			for element in current.find_elements(
				AppiumBy.ACCESSIBILITY_ID, "test-latitude"
			)
		)
	)
	latitude = driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-latitude")
	wait.until(
		lambda current: any(
			element.text.startswith("106.629")
			for element in current.find_elements(
				AppiumBy.ACCESSIBILITY_ID, "test-longitude"
			)
		)
	)
	longitude = driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-longitude")
	assert latitude.text == "10.8231"
	assert longitude.text.startswith("106.629")
	assert driver.save_screenshot(str(SCREENSHOT_DIR / "geo_location.png"))

	driver.press_keycode(AndroidKey.BACK)
	_wait(driver).until(EC.visibility_of_element_located(PRODUCTS))


def test_virtual_keyboard_and_device_keys(driver):
	_logout(driver)
	_login(driver)

	driver.find_element(
		AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART"
	).click()
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Cart").click()
	wait = _wait(driver)
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Cart Content")
		)
	)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-CHECKOUT").click()

	first_name = wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-First Name")
		)
	)
	first_name.click()
	first_name.send_keys("Huy")
	driver.press_keycode(AndroidKey.TAB)
	driver.find_element(
		AppiumBy.ACCESSIBILITY_ID, "test-Last Name"
	).send_keys("Nguyen")
	driver.find_element(
		AppiumBy.ACCESSIBILITY_ID, "test-Zip/Postal Code"
	).send_keys("700000")

	driver.press_keycode(AndroidKey.ENTER)
	if driver.is_keyboard_shown():
		driver.hide_keyboard()
	assert not driver.is_keyboard_shown()
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-CONTINUE").click()
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.XPATH, '//*[@text="CHECKOUT: OVERVIEW"]')
		)
	)
	assert driver.save_screenshot(str(SCREENSHOT_DIR / "keyboard_checkout.png"))
	driver.press_keycode(AndroidKey.BACK)
	wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-First Name")
		)
	)
