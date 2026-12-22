import os
import logging
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)

def test_add_product_to_cart(page: Page):
    logger.info("Step 1: Navigate to start URL")
    page.goto("https://www.saucedemo.com")

    logger.info("Step 2: Enter username")
    page.get_by_placeholder("Username").fill("standard_user")

    logger.info("Step 3: Enter password")
    page.get_by_placeholder("Password").fill("secret_sauce")

    logger.info("Step 4: Click the Login button")
    page.get_by_role("button", name="Login").click()

    logger.info("Step 5: Click the Add to cart button for 'Sauce Labs Backpack'")
    page.get_by_role("button", name="Add to cart").first.click()

    logger.info("Step 6: Click the shopping cart icon")
    page.locator(".shopping_cart_link").click()

    logger.info("Expected: The cart page is displayed")
    expect(page.get_by_text("Your Cart")).to_be_visible()

    logger.info("Expected: 'Sauce Labs Backpack' is listed in the cart")
    expect(page.get_by_text("Sauce Labs Backpack")).to_be_visible()

    logger.info("Expected: The cart badge shows 1")
    expect(page.locator(".shopping_cart_badge")).to_have_text("1")
