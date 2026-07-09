# API Reference

The Backend API is built with Flask and follows RESTful principles. All endpoints are prefixed with `/api/v1`.
Authentication is handled via JWT (JSON Web Tokens) passed in the `Authorization` header as `Bearer <token>`.

*Note: Swagger/OpenAPI interactive documentation is also available locally via Flasgger when the backend is running.*

## Authentication (`/api/v1/auth`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/login` | Authenticate user and receive access & refresh tokens | No |
| `POST` | `/register` | Register a new Customer account | No |
| `POST` | `/logout` | Invalidate current access token (Blocklist) | Yes |
| `GET` | `/me` | Get current logged-in user profile | Yes |
| `PUT` | `/profile` | Update current user profile | Yes |
| `PATCH` | `/change-password` | Update current user password | Yes |

## Tickets (`/api/v1/tickets`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | List tickets (Supports search, filter, pagination) | Yes |
| `POST` | `/` | Create a new ticket (Auto-routes and assigns SLA) | Yes |
| `GET` | `/<id>` | Get ticket details including comments and activity | Yes |
| `PATCH` | `/<id>/status` | Update ticket status | Yes (Agent/Admin) |
| `PATCH` | `/<id>/priority`| Update ticket priority manually | Yes (Agent/Admin) |
| `PATCH` | `/<id>/reassign`| Reassign ticket to another agent | Yes (Agent/Admin) |
| `POST` | `/<id>/escalate`| Escalate ticket to Critical status | Yes (Agent/Admin) |
| `DELETE`| `/<id>` | Soft delete a ticket | Yes (Agent/Admin) |
| `POST` | `/<id>/restore` | Restore a soft-deleted ticket | Yes (Agent/Admin) |
| `POST` | `/bulk-assign` | Assign multiple tickets to an agent | Yes (Agent/Admin) |
| `POST` | `/bulk-status` | Update status for multiple tickets | Yes (Agent/Admin) |

## Users (`/api/v1/users`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | List all users (Paginated) | Yes (Admin) |
| `POST` | `/` | Create a new user (Agent/Admin/Customer) | Yes (Admin) |
| `PUT` | `/<id>` | Update user details and roles | Yes (Admin) |
| `DELETE`| `/<id>` | Delete a user | Yes (Admin) |

## Departments (`/api/v1/departments`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | List all departments and statistics | Yes |
| `POST` | `/` | Create a new department | Yes (Admin) |
| `PUT` | `/<id>` | Update department name | Yes (Admin) |
| `DELETE`| `/<id>` | Delete a department | Yes (Admin) |

## Dashboard (`/api/v1/dashboard`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/stats` | Get KPI cards data (Total, Open, Overdue) | Yes (Agent/Admin) |
| `GET` | `/charts/status`| Data for Tickets by Status doughnut chart | Yes (Agent/Admin) |
| `GET` | `/charts/priority`| Data for Tickets by Priority pie chart | Yes (Agent/Admin) |
| `GET` | `/charts/trends`| Data for Monthly Trends line chart | Yes (Admin) |
| `GET` | `/charts/agent-performance`| Data for top agent performance bar chart | Yes (Admin) |
| `GET` | `/charts/department-performance`| Data for department load bar chart | Yes (Admin) |

## Reports (`/api/v1/reports`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/export/csv` | Download filtered ticket list as CSV | Yes (Admin) |
| `GET` | `/export/excel`| Download filtered ticket list as Excel (XLSX) | Yes (Admin) |
| `GET` | `/export/pdf` | Download filtered ticket list as PDF | Yes (Admin) |

## Notifications (`/api/v1/notifications`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | List user notifications | Yes |
| `PATCH` | `/<id>/read` | Mark specific notification as read | Yes |
| `POST` | `/read-all` | Mark all notifications as read | Yes |
| `DELETE`| `/<id>` | Delete specific notification | Yes |
