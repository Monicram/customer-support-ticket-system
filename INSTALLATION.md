# Installation Guide

The Customer Support Ticket Management System is fully containerized using Docker, ensuring a smooth and consistent setup process across any environment.

## Prerequisites

Ensure you have the following installed on your machine:
- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

## Quick Start (Production & Development)

1. **Clone the repository** (if applicable) and navigate to the root directory where `docker-compose.yml` is located.
2. **Build and start the containers**:
   ```bash
   docker compose up --build -d
   ```
   This command will:
   - Download the official MySQL, Python, and Nginx images.
   - Build the custom backend API and frontend SPA containers.
   - Run database migrations (`flask db upgrade`) automatically via the entrypoint script.
   - Seed the database with sample data (Admin, Agents, Customers, Tickets).

3. **Verify running containers**:
   ```bash
   docker compose ps
   ```
   You should see `db`, `backend`, and `frontend` containers in the "Up" state.

4. **Access the Application**:
   - **Frontend UI**: Open your browser to [http://localhost](http://localhost)
   - **Backend API**: Accessible internally or via [http://localhost:5000/api/v1](http://localhost:5000/api/v1)

## Environment Variables

The system relies on an `.env` file located in `backend/.env`. A default is provided in the repository for quick testing, but for production, ensure you define:
```env
FLASK_APP=run.py
FLASK_ENV=production
SECRET_KEY=your_super_secret_key_change_me
JWT_SECRET_KEY=your_jwt_secret_key_change_me
DATABASE_URL=mysql+pymysql://ticket_user:ticket_password@db/ticket_system
```

## Troubleshooting

- **Database Connection Errors on First Run**: MySQL sometimes takes a few extra seconds to initialize. The `entrypoint.sh` script includes a retry loop to wait for MySQL, but if it fails, simply restart the backend:
  ```bash
  docker compose restart backend
  ```
- **Clearing Data**: To completely reset the database and remove all volumes (including uploads):
  ```bash
  docker compose down -v
  ```
