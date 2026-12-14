# Development image. Pin a verified base image digest before any production use.
FROM python:3.12-slim
WORKDIR /opt/pia
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=10001:10001 app ./app
COPY --chown=10001:10001 scripts ./scripts
COPY --chown=10001:10001 fixtures ./fixtures
COPY --chown=10001:10001 tests ./tests
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
CMD ["python","-m","scripts.demo"]
