from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def wait_for_message(browser, text):
    WebDriverWait(browser, 10).until(
        EC.text_to_be_present_in_element((By.ID, "message"), text))


def borrow(browser, name, book):
    browser.find_element(By.ID, "student").send_keys(name)
    Select(browser.find_element(By.ID, "book")).select_by_visible_text(book)
    browser.find_element(By.ID, "borrow").click()
    wait_for_message(browser, "Book borrowed")


def test_home_page_lists_books(browser):
    assert browser.title == "Campus Library"
    assert len(browser.find_elements(By.CSS_SELECTOR, "#books tr")) == 5


def test_borrow_and_return_workflow(browser):
    before = int(browser.find_element(By.ID, "copies-1").text)
    borrow(browser, "Selenium Student", "Clean Code")
    assert int(browser.find_element(By.ID, "copies-1").text) == before - 1
    assert "Selenium Student" in browser.find_element(By.ID, "loans").text
    browser.find_element(By.CSS_SELECTOR, "#loans .return").click()
    wait_for_message(browser, "Book returned")
    assert int(browser.find_element(By.ID, "copies-1").text) == before
