FROM node:20-bookworm

# Install Python
RUN apt-get update && apt-get install -y \
    python3 \
    python3-venv \
    python3-pip \
    git \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy all project files
COPY . .

# React dependencies
WORKDIR /app/app
RUN npm install

# Python environment
WORKDIR /app
RUN python3 -m venv venv
ENV PATH="/app/venv/bin:$PATH"

# Python dependencies
RUN pip install --no-cache-dir \
    GitPython \
    langchain \
    langchain-google-genai \
    google-generativeai

EXPOSE 3000

# Run the watcher with venv Python
CMD ["/app/venv/bin/python", "commit_watcher.py"]