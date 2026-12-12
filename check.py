import os
import re
import requests
from playwright.sync_api import sync_playwright

URL = "https://www.fansale.de/en/event/malcolm-todd-do-that-again-tour-columbiahalle-22115205/"
MAX_PRICE = 200.0
USER_ID = "805706781103489064"
WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]

def check_tickets():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            channel="chrome",
            args=[
                "--disable-http2",
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
        )
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="de-DE",
            viewport={"width": 1920, "height": 1080},
        )
        page = context.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)

        elements = page.locator("[data-qa^='resale-entry-price-for-big']").all_inner_texts()
        prices = []
        for text in elements:
            match = re.search(r"(\d+[.,]\d{2})", text)
            if match:
                prices.append(float(match.group(1).replace(",", ".")))

        browser.close()

        if not prices:
            print("Не са открити цени на страницата.")
            return

        lowest = min(prices)
        print(f"Най-ниска открита цена: € {lowest:.2f}")

        if lowest < MAX_PRICE:
            msg = {
                "content": f"<@{USER_ID}> 🎟️ Открит евтин билет за Malcolm Todd за **€ {lowest:.2f}**! Провери fanSALE: {URL}"
            }
            requests.post(WEBHOOK_URL, json=msg, timeout=15)
            print("Изпратено известие в Discord!")

if __name__ == "__main__":
    check_tickets()
