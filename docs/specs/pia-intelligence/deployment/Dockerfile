# Local, synthetic demo only. Pin verified digest before any release.
FROM python:3.12-slim
WORKDIR /opt/pia
COPY --chown=10001:10001 examples/ ./examples/
COPY --chown=10001:10001 tests/ ./tests/
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1
CMD ["python","examples/demo.py"]
