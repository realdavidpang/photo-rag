# photo-rag dev image (M4 fills this in properly).
# Right now this is a placeholder so `docker compose config` works and the
# final shape is visible from day one.
#
# M4 TODO (hints):
#   - multi-stage: builder installs `uv sync --extra all`, runtime copies .venv
#   - indexing (GPU) stays OUT of the image -- it runs on the host via WSL2;
#     only the search API needs a container (CPU is plenty for serving)
#   - non-root user, pinned base image tag (python:3.12-slim)

FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
# RUN pip install uv && uv sync --extra web   # <- M4: uncomment & optimize
CMD ["echo", "photo-rag M4 placeholder -- see TODO in Dockerfile"]