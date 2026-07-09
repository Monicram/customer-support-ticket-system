# Entity Relationship (ER) Diagram

The following diagram illustrates the database schema and relationships for the Customer Support Ticket Management System.

```mermaid
erDiagram
    User ||--o{ Ticket : "creates (as customer)"
    User ||--o{ Ticket : "assigned (as agent)"
    User ||--o{ TicketComment : "writes"
    User ||--o{ ActivityLog : "performs"
    User ||--o{ Notification : "receives"
    User }o--|| Role : "has"
    User }o--o| Department : "belongs to"
    
    Department ||--o{ Ticket : "handles"
    
    Ticket ||--o{ TicketComment : "contains"
    Ticket ||--o{ Attachment : "has"
    Ticket ||--o{ ActivityLog : "generates"
    Ticket ||--o{ Notification : "triggers"
    
    Role {
        int id PK
        string name "Admin, Agent, Customer"
    }
    
    Department {
        int id PK
        string name
    }
    
    User {
        int id PK
        string name
        string email
        string password_hash
        string phone
        string avatar
        boolean is_active
        datetime last_login
        datetime created_at
        int role_id FK
        int department_id FK
    }
    
    Ticket {
        int id PK
        string ticket_number
        string subject
        text description
        string status
        string priority
        string category
        datetime sla_deadline
        datetime first_response_at
        datetime resolved_at
        datetime closed_at
        int resolution_time
        boolean is_deleted
        datetime created_at
        int customer_id FK
        int assigned_to FK
        int department_id FK
    }
    
    TicketComment {
        int id PK
        text content
        boolean is_internal
        datetime created_at
        int ticket_id FK
        int user_id FK
    }
    
    Attachment {
        int id PK
        string filename
        string filepath
        int file_size
        string content_type
        datetime uploaded_at
        int ticket_id FK
        int uploaded_by FK
    }
    
    ActivityLog {
        int id PK
        string action
        text details
        string old_value
        string new_value
        string ip_address
        datetime created_at
        int user_id FK
        int ticket_id FK
    }
    
    Notification {
        int id PK
        string notification_type
        text message
        boolean is_read
        datetime created_at
        int user_id FK
        int ticket_id FK
    }
    
    TokenBlocklist {
        int id PK
        string jti
        datetime created_at
    }
```
