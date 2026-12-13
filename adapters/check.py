"""Protocol parity check against a fixed offline document, outside the queue."""

import os
import subprocess
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

from apps.browser import site


def main():
    with sync_playwright() as pw:
        exe = os.getenv("CHROME_BIN", pw.chromium.executable_path)
    fixture = site("catalog")
    subprocess.run(
        ["node", "adapters/puppeteer.mjs"],
        input=fixture,
        text=True,
        env={**os.environ, "CHROME_BIN": exe},
        check=True,
        timeout=35,
    )
    options = webdriver.ChromeOptions()
    options.binary_location = str(Path(exe).resolve())
    options.add_argument("--headless")
    options.add_argument("--disable-background-networking")
    service = Service(os.environ["CHROMEDRIVER"])
    with webdriver.Chrome(options=options, service=service) as driver:
        driver.execute_cdp_cmd("Network.enable", {})
        driver.execute_cdp_cmd(
            "Network.emulateNetworkConditions",
            {
                "offline": True,
                "latency": 0,
                "downloadThroughput": 0,
                "uploadThroughput": 0,
            },
        )
        driver.get("data:text/html;charset=utf-8," + quote(fixture))
        price = driver.find_element(By.TAG_NAME, "input")
        price.clear()
        price.send_keys("100")
        driver.find_element(By.TAG_NAME, "button").click()
        rows = driver.find_elements(By.CSS_SELECTOR, "tr:not([hidden])")
        if (
            len(rows) != 1
            or rows[0].find_element(By.TAG_NAME, "td").text != "Orbit Mini"
        ):
            raise ValueError("Unexpected results")
        print("Selenium verified", driver.capabilities["browserVersion"])


if __name__ == "__main__":
    main()
