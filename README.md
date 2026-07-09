# Customer Support Ticket Management System

A **production-ready Customer Support Ticket Management System** built to streamline customer issue tracking, assignment, collaboration, and resolution. The application provides secure authentication, intelligent ticket routing, SLA monitoring, analytics dashboards, and reporting features, making it suitable for enterprise helpdesk operations.

---

## Features

### Authentication & Security

* JWT Authentication
* Secure Login & Registration
* Role-Based Access Control (Admin, Agent, Customer)
* Password Hashing
* Token Refresh & Logout
* Protected REST APIs

### Ticket Management

* Create, update, assign, and resolve tickets
* Automatic priority detection using keywords
* Automatic ticket assignment to the least busy support agent
* Ticket timeline and activity history
* Internal notes and customer comments
* Ticket escalation
* Soft delete and restore

### SLA Management

* Automatic SLA deadline calculation
* SLA breach detection
* Resolution time tracking
* First response time monitoring

### Dashboard & Analytics

* Real-time dashboard
* Tickets by Status
* Tickets by Priority
* Monthly Trends
* Agent Performance
* Department Performance
* SLA Compliance
* Average Resolution Time

### Reports

* Export reports as:

  * CSV
  * Excel
  * PDF

### Notifications

* Ticket assignment notifications
* Status update notifications
* SLA alerts
* Comment notifications

### User & Department Management

* Complete CRUD operations
* Search and Pagination
* Role Management
* Department Statistics

### File Management

* Attachment Uploads
* Secure File Downloads
* File Validation

### Deployment

* Dockerized Architecture
* Docker Compose Support
* Automatic Database Migration
* Automatic Seed Data

---

## Tech Stack

### Backend

* Python
* Flask
* SQLAlchemy
* Flask-Migrate
* Flask-JWT-Extended
* MySQL
* REST APIs

### Frontend

* HTML5
* CSS3
* JavaScript
* Bootstrap 5
* Chart.js

### Database

* MySQL

### DevOps

* Docker
* Docker Compose

### Documentation & Testing

* Swagger (Flasgger)
* Postman Collection
* Pytest

---

## Project Structure

```text
customer-support-ticket-system/
│
├── backend/
│   ├── app/
│   │   ├── controllers/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── models/
│   │   ├── middleware/
│   │   ├── utils/
│   │   ├── config/
│   │   └── extensions.py
│   ├── migrations/
│   ├── tests/
│   ├── run.py
│   └── requirements.txt
│
├── frontend/
│   ├── css/
│   ├── js/
│   ├── assets/
│   ├── index.html
│   ├── register.html
│   └── dashboard.html
│
├── docker-compose.yml
├── README.md
└── .env.example
```

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/Monicram/customer-support-ticket-system.git
cd customer-support-ticket-system
```

### Configure Environment Variables

Create a `.env` file using `.env.example`.

### Start the Application

```bash
docker compose up --build
```

The application will automatically:

* Build Docker containers
* Start MySQL
* Apply database migrations
* Seed sample data
* Launch the backend and frontend

---

## Sample Credentials

### Admin

```text
Email: admin@example.com
Password: password123
```

### Support Agent

```text
Email: agent@example.com
Password: password123
```

### Customer

```text
Email: customer@example.com
Password: password123
```

---

## REST API Modules

* Authentication
* Users
* Departments
* Tickets
* Comments
* Attachments
* Notifications
* Dashboard
* Reports
* Search

---

## Key Features

* Secure JWT Authentication
* Role-Based Access Control
* Automated Ticket Routing
* SLA Monitoring
* Advanced Search & Filtering
* Analytics Dashboard
* Report Generation
* File Attachments
* Activity Logging
* Dockerized Deployment
* Responsive User Interface

---

## Future Enhancements

* Email Notifications
* Real-time WebSocket Updates
* Multi-language Support
* AI-based Ticket Categorization
* Sentiment Analysis
* Mobile Application

---

## Author

**Monica R**

Aspiring Software Engineer | Computer Science Engineering Student

---

## License

This project is intended for educational, portfolio, and demonstration purposes.
