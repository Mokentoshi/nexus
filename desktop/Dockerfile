FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends xvfb xauth x11vnc novnc websockify python3-tk scrot tk libx11-6 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pyautogui==0.9.54 Pillow==13.0.0 uvicorn==0.56.0 fastapi==0.168.0 && useradd --create-home nexus
WORKDIR /home/nexus
COPY service.py .
USER nexus
CMD ["xvfb-run","-a","-s","-screen 0 960x600x24 -nolisten tcp","python","service.py"]
