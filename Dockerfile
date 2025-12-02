# Dockerfile for AI Resume Optimizer app
FROM python:3.11-slim

# Prevent Python from writing .pyc files & buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set workdir
WORKDIR /app

# Install system deps (pypdf has no heavy deps, this is mostly for safety)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY . /app

# Streamlit config (to allow access from outside container)
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV STREAMLIT_SERVER_PORT=8501

# Expose app port
EXPOSE 8501

# Default command: run Streamlit app
CMD ["streamlit", "run", "resume_optimizer_app.py", "--server.address=0.0.0.0", "--server.port=8501"]
