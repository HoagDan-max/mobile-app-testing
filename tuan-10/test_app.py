import subprocess
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


APPIUM_SERVER_URL = "http://127.0.0.1:4723"
PACKAGE_NAME = "com.swaglabsmobileapp"
ACTIVITY_NAME = "com.swaglabsmobileapp.SplashActivity"
SCREENSHOT_DIR = Path(__file__).parent / "anh"
WAIT_SECONDS = 30
PRODUCTS = (AppiumBy.ACCESSIBILITY_ID, "test-Item title")
USERNAME = (AppiumBy.ACCESSIBILITY_ID, "test-Username")
DEVICES = (
	pytest.param(
		{
			"udid": "emulator-5554",
			"avd": "Pixel_5",
			"platform_version": "12",
			"screen_size": (1080, 2340),
		},
		id="pixel-5-android-12",
	),
	pytest.param(
		{
			"udid": "emulator-5556",
			"avd": "Tuan10_Small_API37",
			"platform_version": "17",
			"screen_size": (720, 1280),
		},
		id="small-phone-android-17",
	),
)


def _wait(driver):
	return WebDriverWait(
		driver,
		WAIT_SECONDS,
		ignored_exceptions=(StaleElementReferenceException,),
	)


def _save_screenshot(driver, device, name):
	SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
	path = SCREENSHOT_DIR / f"{device['avd']}_{name}.png"
	assert driver.save_screenshot(str(path)), f"Could not save {path}"


def _ignore_orientation_request(device, ignore):
	subprocess.run(
		[
			"adb",
			"-s",
			device["udid"],
			"shell",
			"cmd",
			"window",
			"set-ignore-orientation-request",
			str(ignore).lower(),
		],
		check=True,
	)


def _dismiss_windowing_prompt(driver, device):
	if (
		device["platform_version"] == "17"
		and not driver.find_elements(*PRODUCTS)
		and not driver.find_elements(*USERNAME)
	):
		size = driver.get_window_size()
		# Android 17's one-time windowing prompt is not exposed to UiAutomator.
		driver.execute_script(
			"mobile: clickGesture",
			{"x": int(size["width"] * 0.9), "y": int(size["height"] * 0.52)},
		)


def _login(driver):
	wait = _wait(driver)
	username = wait.until(
		EC.visibility_of_element_located(USERNAME)
	)
	username.send_keys("standard_user")
	driver.find_element(
		AppiumBy.ACCESSIBILITY_ID, "test-Password"
	).send_keys("secret_sauce")
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-LOGIN").click()
	wait.until(EC.visibility_of_element_located(PRODUCTS))


def _show_products(driver):
	wait = _wait(driver)
	wait.until(
		lambda current: current.find_elements(*PRODUCTS)
		or current.find_elements(
			AppiumBy.ACCESSIBILITY_ID, "test-Username"
		)
	)
	if not driver.find_elements(*PRODUCTS):
		_login(driver)
	return wait.until(EC.visibility_of_element_located(PRODUCTS))


@pytest.fixture(scope="module", params=DEVICES)
def device(request):
	return request.param


@pytest.fixture(scope="module")
def driver(device):
	options = UiAutomator2Options()
	options.load_capabilities(
		{
			"platformName": "Android",
			"automationName": "UiAutomator2",
			"deviceName": "Android Emulator",
			"udid": device["udid"],
			"avd": device["avd"],
			"platformVersion": device["platform_version"],
			"appPackage": PACKAGE_NAME,
			"appActivity": ACTIVITY_NAME,
			"appWaitDuration": 30000,
			"noReset": True,
		}
	)

	app_driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
	try:
		app_driver.update_settings({"waitForIdleTimeout": 0})
		app_driver.activate_app(PACKAGE_NAME)
		_show_products(app_driver)
		yield app_driver
	finally:
		app_driver.quit()


def test_rotate_products_and_product_detail(driver, device):
	wait = _wait(driver)
	original_orientation = driver.orientation
	portrait_size = driver.get_window_size()
	assert portrait_size["height"] > portrait_size["width"]
	assert wait.until(EC.visibility_of_element_located(PRODUCTS))
	_save_screenshot(driver, device, "products_portrait")

	product = wait.until(
		EC.element_to_be_clickable(
			(AppiumBy.XPATH, '//*[@text="Sauce Labs Backpack"]')
		)
	)
	product_rect = product.rect
	assert product_rect["width"] > 0
	assert product_rect["height"] > 0
	product.click()
	detail = wait.until(
		EC.visibility_of_element_located(
			(AppiumBy.ACCESSIBILITY_ID, "test-Inventory item page")
		)
	)
	assert detail.is_displayed()
	_save_screenshot(driver, device, "detail_portrait")
	driver.back()
	wait.until(EC.visibility_of_element_located(PRODUCTS))

	_ignore_orientation_request(device, True)
	try:
		driver.orientation = "LANDSCAPE"
		wait.until(
			lambda current: current.get_window_size()["width"]
			> current.get_window_size()["height"]
		)
		login = wait.until(
			EC.visibility_of_element_located(
				(AppiumBy.ACCESSIBILITY_ID, "test-Username")
			)
		)
		assert login.is_displayed()
		_save_screenshot(driver, device, "portrait_locked_in_landscape")
	finally:
		try:
			driver.orientation = original_orientation
		finally:
			_ignore_orientation_request(device, False)

	wait.until(
		lambda current: current.get_window_size()["height"]
		> current.get_window_size()["width"]
	)
	_dismiss_windowing_prompt(driver, device)
	_show_products(driver)


def test_background_reopen_and_notifications(driver, device):
	wait = _wait(driver)
	_show_products(driver)

	driver.background_app(-1)
	assert wait.until(
		lambda current: current.query_app_state(PACKAGE_NAME) in (2, 3)
	)
	driver.activate_app(PACKAGE_NAME)
	assert wait.until(
		lambda current: current.query_app_state(PACKAGE_NAME) == 4
	)
	_show_products(driver)
	_save_screenshot(driver, device, "reopened_app")

	driver.open_notifications()
	wait.until(lambda current: "com.android.systemui" in current.page_source)
	_save_screenshot(driver, device, "notifications")
	driver.back()
	wait.until(lambda current: "com.android.systemui" not in current.page_source)
	_show_products(driver)
	assert driver.query_app_state(PACKAGE_NAME) == 4


def test_about_opens_another_app_and_returns(driver, device):
	wait = _wait(driver)
	driver.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Menu").click()
	wait.until(
		EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-ABOUT"))
	).click()

	assert wait.until(
		lambda current: current.current_package != PACKAGE_NAME
		and current.current_activity != ".MainActivity"
	)
	external_package = driver.current_package
	external_activity = driver.current_activity
	assert external_package == "com.android.chrome"
	assert external_activity

	driver.back()
	driver.activate_app(PACKAGE_NAME)
	assert wait.until(
		lambda current: current.current_package == PACKAGE_NAME
	)
	_show_products(driver)


def test_same_tests_run_on_two_emulators(driver, device):
	assert driver.current_package == PACKAGE_NAME
	assert device["udid"] in ("emulator-5554", "emulator-5556")
	assert device["avd"] in ("Pixel_5", "Tuan10_Small_API37")
	assert driver.capabilities["platformVersion"] == device["platform_version"]
	size = driver.get_window_size()
	assert (size["width"], size["height"]) == device["screen_size"]
