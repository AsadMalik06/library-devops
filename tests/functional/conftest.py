import os

import pytest
from selenium import webdriver

BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")


@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    for flag in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage"):
        options.add_argument(flag)
    remote = os.getenv("SELENIUM_REMOTE_URL")
    if remote:
        driver = webdriver.Remote(command_executor=remote, options=options)
    else:
        driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)
    driver.get(BASE_URL)
    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot whenever a test fails."""
    result = (yield).get_result()
    if result.when == "call" and result.failed and "browser" in item.funcargs:
        os.makedirs("reports/screenshots", exist_ok=True)
        item.funcargs["browser"].save_screenshot(f"reports/screenshots/{item.name}.png")
