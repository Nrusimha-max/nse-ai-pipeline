# Dockerfile
FROM python:3.10-slim

WORKDIR /opt/app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the app code correctly (not nested)
COPY ./app /opt/app

# Run Prefect flow
CMD ["python", "-u", "prefect_flow.py"]
