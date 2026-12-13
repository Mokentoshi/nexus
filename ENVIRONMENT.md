# Local environment • 13 December 2026

Windows 11 Pro x64, Intel Core i5-14600K and NVIDIA GeForce RTX 5070 Ti. At initial inspection about 14,164 MiB VRAM and 16 GB system memory were available. E: had over 200 GB free. No new weights or GPU drivers downloaded.

WSL 3.0.5.0 installed with user approval, no distribution and no restart. WSL status reported unavailable virtualization. Firmware virtualization reported false. No BIOS, driver, firewall or policy modifications performed by project scripts. Follow [Microsoft's WSL troubleshooting guide](https://learn.microsoft.com/en-us/windows/wsl/troubleshooting) if enabling virtualization later. System changes and reboot require separate authorization. Docker Engine unavailable. Standalone Compose successfully validated both the default and monitor configurations.

The current working directory is E:\Ai-eng\nexus. The prepared native command uses .venv and the static export. Ollama 0.40.21 supplied a local Q4 model whose tag is recorded in benchmarks/vision. The local .tools/model tag file, virtual environments, databases and installed binaries are excluded from Git. The app binds to 127.0.0.1:8765 and uses nexus.db. No cloud API key was required.
