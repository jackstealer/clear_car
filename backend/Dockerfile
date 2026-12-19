FROM python:3.13-slim

WORKDIR /app

# Build with --build-arg REQUIREMENTS=requirements-ml.txt to run the trained models
ARG REQUIREMENTS=requirements.txt
COPY requirements*.txt ./
RUN pip install --no-cache-dir -r ${REQUIREMENTS}

COPY . .

RUN useradd --system clearcar && mkdir -p uploads && chown clearcar uploads
USER clearcar

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
