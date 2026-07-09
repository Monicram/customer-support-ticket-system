# Customer Support Ticket Management System

A production-ready, full-stack application for managing customer support tickets, featuring role-based access, automated workflows, SLA tracking, and an analytics dashboard.

## Tech Stack
- **Backend**: Python, Flask, SQLAlchemy, MySQL
- **Frontend**: HTML5, Vanilla JavaScript, Bootstrap 5, Chart.js, Custom CSS
- **Infrastructure**: Docker, Docker Compose, Nginx

## Features
- **User Roles**: Admin, Support Agent, Customer.
- **Ticket Management**: Create, assign, update status/priority, and reply.
- **Automation**: Keyword-based priority detection and SLA deadline calculation.
- **Internal Notes**: Agents can communicate privately on tickets.
- **Dashboard**: Real-time analytics and Chart.js visualizations for Admins.
- **Attachments**: Secure local file uploads for tickets.
- **Activity Logs**: Audit trails for all ticket actions.

## Quick Start (Docker)

To run the entire application using Docker Compose, simply run:

```bash
docker compose up --build
```

This will automatically:
1. Start a MySQL database container.
2. Start the Flask backend API (port 5000).
3. Start the Nginx frontend server (port 80).
4. Run database migrations.
5. Seed the database with sample data (Admin, Agents, Customers, Tickets).

### Accessing the Application
- **Frontend**: `http://localhost:80`
- **Backend API**: `http://localhost:5000/api/v1`

### Sample Login Credentials
- **Admin**: `admin@example.com` / `password123`
- **Agent**: `agent1@example.com` / `password123`
- **Customer**: `customer1@example.com` / `password123`

## Project Architecture
- Clean Architecture (Controllers -> Services -> Repositories -> Models).
- Centralized exception handling and JWT authentication.
- API is fully RESTful.
