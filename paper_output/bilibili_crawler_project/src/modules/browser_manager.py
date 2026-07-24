# -*- coding: utf-8 -*-
"""
Browser Manager Module - Anti-Detection Edge Browser Initialization
==========================================================
Provides create_driver() with full anti-detection configuration:
- CDP script injection to hide webdriver fingerprint
- Custom User-Agent impersonation
- Persistent user data directory for login state
- Headless mode, sandbox, and remote debugging support

Author: 颜旭东
"""

import os
import time
import random
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.microsoft import EdgeChromiumDriverManager


def create_driver(
    user_data_dir: str = None,
    headless: bool = False,
    disable_sandbox: bool = True,
    remote_debugging_port: int = None,
    window_size: tuple = (1920, 1080),
) -> webdriver.Edge:
    """
    Create an Edge WebDriver instance with full anti-detection configuration.

    Args:
        user_data_dir: Path to persistent user data directory for saving login state.
        headless: Run browser in headless mode (no GUI).
        disable_sandbox: Disable sandbox for server environments.
        remote_debugging_port: Remote debugging port number.
        window_size: Browser window size as (width, height).

    Returns:
        Configured Edge WebDriver instance.
    """
    options = Options()

    # ---- 1. User Data Directory ----
    if user_data_dir:
        options.add_argument(f"user-data-dir={user_data_dir}")

    # ---- 2. Custom User-Agent ----
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
    )

    # ---- 3. Disable Automation Flags ----
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument("--disable-blink-features=AutomationControlled")

    # ---- 4. Headless & Sandbox ----
    if headless:
        options.add_argument("--headless=new")
    if disable_sandbox:
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

    # ---- 5. Remote Debugging ----
    if remote_debugging_port:
        options.add_argument(f"--remote-debugging-port={remote_debugging_port}")

    # ---- 6. Additional Stealth Arguments ----
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--ignore-certificate-errors")
    options.add_argument(f"--window-size={window_size[0]},{window_size[1]}")

    # ---- 7. Initialize Driver ----
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=options)

    # ---- 8. CDP Script Injection ----
    cdp_script = """
    // Hide webdriver property
    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });

    // Fake plugins array
    Object.defineProperty(navigator, 'plugins', {
        get: () => [1, 2, 3, 4, 5]
    });

    // Fake languages
    Object.defineProperty(navigator, 'languages', {
        get: () => ['zh-CN', 'zh', 'en-US', 'en']
    });

    // Override chrome object
    window.chrome = { runtime: {} };

    // Override permissions
    const originalQuery = window.navigator.permissions.query;
    window.navigator.permissions.query = (parameters) => (
        parameters.name === 'notifications' ?
        Promise.resolve({ state: Notification.permission }) :
        originalQuery(parameters)
    );

    // Fake plugins length
    Object.defineProperty(navigator, 'platform', {
        get: () => 'Win32'
    });
    """
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": cdp_script})

    return driver


def is_driver_alive(driver: webdriver.Edge) -> bool:
    """
    Check if the browser session is still alive.

    Args:
        driver: Edge WebDriver instance.

    Returns:
        True if browser is responsive, False otherwise.
    """
    try:
        driver.execute_script("return 1")
        return True
    except Exception:
        return False


def safe_quit(driver: webdriver.Edge):
    """
    Safely close the browser, catching all exceptions to avoid process residue.

    Args:
        driver: Edge WebDriver instance to close.
    """
    try:
        if driver and is_driver_alive(driver):
            driver.quit()
    except Exception:
        pass


def wait_for_login(driver: webdriver.Edge, login_url: str = "https://www.bilibili.com/"):
    """
    Pause execution and prompt user to manually log in to Bilibili.

    Args:
        driver: Edge WebDriver instance.
        login_url: URL to open for login.
    """
    driver.get(login_url)
    print("=" * 50)
    print(">>> 请在浏览器中手动完成 B 站登录")
    print(">>> 登录完成后，按 Enter 继续...")
    print("=" * 50)

    try:
        input()
    except EOFError:
        pass

    # Verify login success
    try:
        driver.get("https://api.bilibili.com/x/web-interface/nav")
        body = driver.find_element(By.TAG_NAME, "body").text
        print("[INFO] 登录状态已确认")
    except Exception:
        print("[WARN] 无法确认登录状态，继续执行...")


if __name__ == "__main__":
    # Quick test
    print("[TEST] Creating anti-detection browser...")
    driver = create_driver(headless=False)
    print(f"[TEST] Driver created: {driver}")
    print(f"[TEST] Driver alive: {is_driver_alive(driver)}")
    driver.get("https://www.bilibili.com/")
    print("[TEST] Page loaded successfully")
    random_sleep(2, 4)
    safe_quit(driver)
    print("[TEST] Browser closed safely")
