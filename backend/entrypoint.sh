#!/bin/bash

# Wait for MySQL to be ready
echo "Waiting for MySQL..."
while ! nc -z $DB_HOST $DB_PORT; do
  sleep 1
done
echo "MySQL is up - executing commands"

# Run migrations
flask db upgrade

# Run seed script
python seed.py

# Start the Flask application
flask run --host=0.0.0.0 --port=5000
