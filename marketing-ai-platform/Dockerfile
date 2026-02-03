# Use an official Python runtime as a parent image
# Slim version to keep enterprise footprint small (Security best practice)
FROM python:3.11-slim

# Set work directory
WORKDIR /app

# Set environment variables
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing pyc files to disc
# PYTHONUNBUFFERED: Ensures logs are flushed immediately (vital for Cloud logging)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . .

# Create a non-root user for security (Enterprise standard)
RUN useradd -m appuser && chown -R appuser /app
USER appuser

# Entry point for the migration CLI
CMD ["python", "src/interfaces/cli/migrate.py"]