FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY enterprise_growth_ai ./enterprise_growth_ai
RUN pip install --no-cache-dir .
CMD ["python", "-m", "enterprise_growth_ai.experiment"]
