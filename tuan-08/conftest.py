from pathlib import Path

import pytest


SCREENSHOT_DIR = Path(__file__).parent / "anh"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
	outcome = yield
	report = outcome.get_result()
	if report.when != "call":
		return

	driver = item.funcargs.get("driver")
	if driver is not None:
		SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
		screenshot = SCREENSHOT_DIR / f"{item.name}.png"
		if not driver.save_screenshot(str(screenshot)):
			raise RuntimeError(f"Could not save test screenshot: {screenshot}")
		failure_screenshot = SCREENSHOT_DIR / f"{item.name}_failed.png"
		if report.failed:
			if not driver.save_screenshot(str(failure_screenshot)):
				raise RuntimeError(
					f"Could not save failure screenshot: {failure_screenshot}"
				)
		elif failure_screenshot.exists():
			failure_screenshot.unlink()
