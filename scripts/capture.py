import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    browser = pw.chromium.launch()
    context = browser.new_context(
        viewport={"width": 1360, "height": 920},
        record_video_dir=folder,
        record_video_size={"width": 1020, "height": 690},
    )
    page = context.new_page()
    page.goto("http://127.0.0.1:8765/")
    page.get_by_text("API online", exact=False).wait_for()
    page.wait_for_timeout(650)
    page.get_by_role("button", name="Run agent", exact=True).click()
    page.get_by_text("success", exact=True).wait_for(timeout=20000)
    page.screenshot(path="docs/result.png")
    page.wait_for_timeout(900)
    context.close()
    source = page.video.path()
    browser.close()
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(source),
            "-vf",
            "fps=6,scale=850:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse",
            "-loop",
            "0",
            str(Path("docs/demo.gif")),
        ],
        check=True,
    )
