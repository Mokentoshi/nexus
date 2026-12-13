import base64
import os
import subprocess
import threading
import tkinter as tk
from pathlib import Path

import pyautogui as mouse
import uvicorn
from fastapi import FastAPI, HTTPException

app = FastAPI()
lock = threading.Lock()
target = Path("result.csv")


def save():
    target.write_text("SKU,Units\nA17," + entry.get() + "\n")


@app.post("/sheet")
def sheet():
    with lock:
        target.unlink(missing_ok=True)
        mouse.click(370, 230)
        mouse.press("end")
        mouse.press("backspace", presses=8)
        mouse.write("42", 0.12)
        mouse.click(430, 330)
        mouse.sleep(0.3)
        if not target.exists():
            raise HTTPException(409)
        subprocess.run(["scrot", "-o", "frame.png"], check=True)
        png = Path("frame.png").read_bytes()
        return {"frame": base64.b64encode(png).decode(), "csv": target.read_text()}


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("960x600+0+0")
    tk.Label(root, text="NEXUS   /   Warehouse   /   Units", font=("Sans", 22)).place(
        x=150, y=80
    )
    tk.Label(root, text="A17", font=("Sans", 18)).place(x=220, y=210)
    entry = tk.Entry(root, font=("Sans", 18))
    entry.place(x=320, y=200, width=250, height=60)
    tk.Button(root, text="Save CSV", command=save).place(
        x=320, y=300, width=250, height=60
    )
    subprocess.Popen(
        [
            "x11vnc",
            "-localhost",
            "-forever",
            "-viewonly",
            "-nopw",
            "-display",
            os.environ["DISPLAY"],
        ]
    )
    subprocess.Popen(["websockify", "--web=/usr/share/novnc", "6080", "localhost:5900"])
    threading.Thread(
        target=uvicorn.run,
        args=(app,),
        kwargs={"host": "0.0.0.0", "port": 8001},
        daemon=True,
    ).start()
    root.mainloop()
