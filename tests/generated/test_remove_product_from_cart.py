import os
import logging
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)

def test_remove_product_from_cart(page: Page) -> None:
    logger.info('Step 1: Open the start URL')
    page.goto("https://www.saucedemo.com")

    logger.info('Step 2: Enter "standard_user" in the Username field')
    page.get_by_placeholder("Username").fill("standard_user")

    logger.info('Step 3: Enter "secret_sauce" in the Password field')
    page.get_by_placeholder("Password").fill(os.environ['secret_sauce'] if 'secret_sauce' in os.environ else "secret_sauce")

    logger.info('Step 4: Click the Login button')
    page.get_by_role("button", name="Login").click()

    logger.info('Step 5: Click the Add to cart button for "Sauce Labs Backpack"')
    page.get_by_role("button", name="Add to cart").first.click()

    logger.info('Step 6: Click the Remove button for "Sauce Labs Backpack"')
    page.get_by_role("button", name="Remove").click()

    logger.info('Verify: The Add to cart button is shown again for "Sauce Labs Backpack"')
    expect(page.get_by_role("button", name="Add to cart").first).to_be_visible()

    logger.info('Verify: The cart badge is not visible')
    expect(page.locator(".shopping_cart_badge")).not_to_be_visible()
