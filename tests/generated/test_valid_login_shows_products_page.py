import os
import logging
from playwright.sync_api import page, expect

logger = logging.getLogger(__name__)

def test_valid_login_shows_products_page(page):
    logger.info("Step 1: Navigate to the start URL")
    page.goto("https://www.saucedemo.com")

    logger.info("Step 2: Enter the username from APP_USERNAME in the Username field")
    page.get_by_role("textbox", name="Username").fill(os.environ["APP_USERNAME"])

    logger.info("Step 3: Enter the password from APP_PASSWORD in the Password field")
    page.get_by_role("textbox", name="Password").fill(os.environ["APP_PASSWORD"])

    logger.info("Step 4: Click the Login button")
    page.get_by_role("button", name="Login").click()

    logger.info("Step 5: Verify the page title text 'Products' is visible")
    expect(page.get_by_text("Products")).to_be_visible()

    logger.info("Step 6: Verify the shopping cart icon is visible")
    expect(page.locator(".shopping_cart_link")).to_be_visible()
