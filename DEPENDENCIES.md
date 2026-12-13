# Reproducibility

Python 3.11.9 on Windows, Python 3.12 target in Docker. Direct packages pinned in requirements.txt, including Playwright 1.66.0, FastAPI 0.168.0, Pydantic 2.14.4, SQLAlchemy 2.1.10 and Alembic 1.20.1. Use pip check after installation. Python transitive packages are resolved at install time.

Node 24.22.3 and project-local npm 12.2.3. See apps/web/package-lock.json for exact resolution. Next.js 16.5.1, React 19.3.1, React Flow 13.1.0, Recharts 3.11.3, TypeScript 6.0.3 and ESLint 10.17.0. TypeScript 6 meets the parser's peer range. The styling layer uses native CSS. Zustand and TanStack Query are installed and not used at runtime.

Optional isolated checks

- Install selenium==4.55.0 in the main environment and run npm ci inside adapters. Set CHROME_BIN and CHROMEDRIVER to matching Chrome for Testing executable paths. Run python -m adapters.check from the root. Tested binaries were 160.0.8195.19, puppeteer-core 26.1.0. Smoke test only, no UI selector.
- Use a separate environment for browser-use==1.0.12 because its Pydantic pin differs. Set CHROME_BIN and run python -m adapters.session using that interpreter. Only local session management is exercised. No generated Python runs.
- Optional pgserver==0.1.4 supplies the Windows PostgreSQL 16.2 test binaries. pip-audit 2.10.1 ran the dependency audit. Docker Compose v5.8.1 standalone was downloaded into ignored .tools and verified against the GitHub release SHA-256.
- The desktop image pins PyAutoGUI 0.9.54 and Pillow 13.0.0. Debian supplies Xvfb, x11vnc, noVNC, scrot and Tk. These require verification on Linux.
