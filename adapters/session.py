"""Local-only Browser Use lifecycle check. No code-writing agent or external page."""

import asyncio
import os
import tempfile

os.environ["ANONYMIZED_TELEMETRY"] = "false"
from browser_use import Browser


async def main():
    with tempfile.TemporaryDirectory() as profile:
        browser = Browser(
            "chromium",
            headless=True,
            executable_path=os.environ["CHROME_BIN"],
            user_data_dir=profile,
        )
        try:
            async with asyncio.timeout(30):
                first = await browser.start()
                second = await browser.start()
                if not first or first != second:
                    raise RuntimeError("Unstable lifecycle")
                print("Browser Use local session verified")
        finally:
            await browser.stop()


if __name__ == "__main__":
    asyncio.run(main())
