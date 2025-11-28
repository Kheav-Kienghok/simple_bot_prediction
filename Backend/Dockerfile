# Stage 1: Build dependencies
FROM python:3.10-slim AS builder

# Install build tools and Java (needed for khmernltk)
RUN apt-get update && \
    apt-get install -y --no-install-recommends default-jre-headless gcc g++ && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy only requirements first to leverage Docker cache
COPY requirements.txt .

# Install dependencies into a temporary folder
RUN pip install --no-cache-dir --target=/app/deps -r requirements.txt


# Stage 2: Runtime image
FROM python:3.10-slim

# Install only Java runtime (not compiler)
RUN apt-get update && \
    apt-get install -y --no-install-recommends default-jre-headless && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy installed Python packages from builder
COPY --from=builder /app/deps /usr/local/lib/python3.10/site-packages

# FIX: Make uvicorn & other CLI tools available
ENV PATH="/usr/local/lib/python3.10/site-packages/bin:${PATH}"

# Copy the application code
COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
