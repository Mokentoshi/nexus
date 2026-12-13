setup:
	python -m pip install -r requirements.txt
	python -m playwright install chromium firefox webkit
	cd apps/web && npm ci && npm run build
	alembic upgrade head
serve:
	python -m uvicorn apps.api:app --port 8765
check:
	ruff check apps desktop migrations tests bench.py
	ruff format --check apps desktop migrations tests bench.py
	mypy apps --exclude web
	cd apps/web && npm run check && npx eslint app && npx prettier --check app
test:
	python -m pytest -q
bench:
	python bench.py
