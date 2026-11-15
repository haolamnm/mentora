# API image for Cloud Run / Render / Railway. Build context is backend/.
# Pinned by digest (same policy as CI). Local: docker build -t mentora-api backend
FROM ghcr.io/astral-sh/uv@sha256:32a7bb39b496babbd997b0a39a4d66c126bdaf5661b302bf6f06abda8deca6ff AS uv

FROM python:3.14-slim-bookworm@sha256:3fe1a0b6c2d6b2ebb572906cdabeca75aeb558c0c17db5ffefbcf8094871c32b
ENV PYTHONUNBUFFERED=1 UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app

# Dependencies first so this layer is cached until the lockfile changes.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

COPY mentora ./mentora
COPY migrations ./migrations

RUN useradd --system --uid 10001 app
USER app

# Hosts inject PORT (Cloud Run uses 8080). Migrations run at startup (lifespan).
ENV PATH="/app/.venv/bin:$PATH" PORT=8039
EXPOSE 8039
CMD ["sh", "-c", "exec uvicorn mentora.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
