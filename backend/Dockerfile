FROM python:3.10-slim

WORKDIR /app

# Install system dependencies (needed for mysqlclient if used, PyMySQL is pure python but good to have netcat for wait-for-it)
RUN apt-get update && apt-get install -y netcat-traditional && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ensure the entrypoint script is executable
RUN chmod +x entrypoint.sh

# Expose port
EXPOSE 5000

# Run the entrypoint script
CMD ["./entrypoint.sh"]
