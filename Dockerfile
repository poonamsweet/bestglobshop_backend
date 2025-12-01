# FROM python:3.12.3-alpine

# WORKDIR /app

# COPY requirements.txt .

# RUN pip install --no-cache-dir -r requirements.txt

# COPY . .

# ENV PYTHONUNBUFFERED 1

# RUN python manage.py collectstatic --noinput

# EXPOSE 8000

# CMD ["gunicorn", "bestglobeshop.wsgi:application", "--bind", "0.0.0.0:8000"]


FROM python:3.12.3-alpine

# Install OS dependencies required to build some Python packages (e.g., psycopg2)
RUN apk update && apk add --no-cache \
    build-base \
    libffi-dev \
    postgresql-dev \
    musl-dev \
    python3-dev \
    jpeg-dev \
    zlib-dev \
    gcc \
    git \
    cargo

# Set work directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Environment variables
ENV PYTHONUNBUFFERED=1

# Expose the port used by Gunicorn
EXPOSE 8000

# Default command to run when container starts
CMD ["python", "-m", "gunicorn", "bestglobeshop.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "2", "--timeout", "120", "--log-level", "debug"]
