# 🤖 Instant AI-Powered Assistant

> **An AI-powered hotel & resort operations assistant that converts natural-language questions into SQL queries, retrieves live information from MySQL, and presents the results as concise, human-friendly answers.**

<p align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python\&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi\&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql\&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-LLM-8E75B2?logo=google\&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-F7DF1E?logo=javascript\&logoColor=black)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-UI-06B6D4?logo=tailwindcss\&logoColor=white)

</p>

---

## 🌟 What is this project?

**Instant AI-Powered Assistant** is a natural-language interface for hotel and resort management data.

Instead of requiring managers or staff to know SQL, they can simply ask questions such as:

```text
"Which staff members are on duty?"

"What items are low in stock?"

"Show upcoming appointments."

"Who is checking in today?"

"What is the cleaning schedule for this property?"
```

The application uses **Google Gemini** to understand the user's intent and generate an appropriate **read-only MySQL `SELECT` query** from the application's known database schema. The backend executes that query against MySQL, then sends the returned data back to Gemini for a concise business-friendly summary.

### In one line

```text
Natural Language → Gemini → SQL → MySQL → Result Data → Gemini → Human-Friendly Answer
```

---

# 🎯 Problem Statement

Hotel and resort operations generate a large amount of structured information:

* Properties
* Managers
* Staff
* Appointments
* Cleaning schedules
* Inventory

Accessing this information traditionally requires navigating dashboards, filters, reports, or writing SQL queries.

This project introduces a conversational layer on top of operational data:

```text
Traditional Workflow
────────────────────────────────────

User
 ↓
Open Database / Dashboard
 ↓
Find Correct Table
 ↓
Apply Filters
 ↓
Interpret Data
 ↓
Answer Question


AI-Assisted Workflow
────────────────────────────────────

User asks a question
        ↓
AI understands intent
        ↓
SQL generated
        ↓
Database queried
        ↓
Results interpreted
        ↓
Natural-language answer
```

The goal is to make operational data **accessible through conversation**.

---

# ✨ Core Features

## 🧠 Natural-Language-to-SQL

Users do not need to know SQL.

The system converts a natural-language request into a database query using Gemini.

Example:

```text
User:
"Which staff members are on duty?"

                ↓

Gemini

                ↓

SELECT name, role
FROM users
WHERE on_duty = 1;
```

The backend explicitly instructs Gemini to generate **only `SELECT` statements**, avoiding `INSERT`, `UPDATE`, `DELETE`, and `DROP` operations.

---

## 🔐 Read-Only Query Design

The SQL-generation prompt enforces:

```text
✅ SELECT
✅ WHERE filtering
✅ Date-aware logic
✅ Known schema only

❌ INSERT
❌ UPDATE
❌ DELETE
❌ DROP
```

This creates a safer boundary between the LLM and the operational database.

> The current implementation is still a prototype and should use stronger SQL validation and database permissions before production deployment.

---

## 📅 Date-Aware Queries

The SQL-generation prompt contains explicit rules for interpreting relative dates:

| User phrase           | SQL interpretation                    |
| --------------------- | ------------------------------------- |
| Today                 | `CURDATE()`                           |
| Tomorrow              | `DATE_ADD(CURDATE(), INTERVAL 1 DAY)` |
| Yesterday             | `DATE_SUB(CURDATE(), INTERVAL 1 DAY)` |
| Past appointments     | Date `< CURDATE()`                    |
| Upcoming appointments | Date `> CURDATE()`                    |

This allows conversational questions such as:

```text
"Who is checking in today?"

"Show me tomorrow's appointments."

"What happened yesterday?"

"Show upcoming appointments."
```

to be translated into date-aware SQL.

---

# 💬 Conversational Data Access

The frontend provides a chatbot-style interface where users can type questions and receive AI-generated answers.

The interface supports:

* Text-based questions
* Enter-to-send interaction
* Chat history within the current page session
* User/assistant message styling
* Error feedback when the backend is unavailable

The frontend calls:

```text
POST /chatbot
```

with:

```json
{
  "query": "What items are low in stock?"
}
```

and displays the returned `response`.

---

# 🏨 Resort Dashboard

The frontend is designed as a resort operations dashboard.

It includes:

```text
┌─────────────────────────────────────────────┐
│              RESORT DASHBOARD               │
├──────────────┬──────────────────┬───────────┤
│ Property     │ Upcoming         │ Inventory │
│ Selection    │ Appointments     │           │
├──────────────┴──────────────────┴───────────┤
│                                             │
│                AI CHATBOT                   │
│                                             │
│  User: What is the cleaning schedule?      │
│                                             │
│  Bot: ...                                   │
│                                             │
├─────────────────────────────────────────────┤
│               Example Questions             │
└─────────────────────────────────────────────┘
```

The current UI contains a property selector, dashboard KPI cards, a chatbot panel, and a list of example questions.

---

# 🏢 Multi-Property Concept

The seeded database contains **10 sample properties**, including:

```text
Taj Mahal Palace
Umaid Bhawan Palace
The Oberoi Udaivilas
ITC Grand Chola
The Leela Palace
Falaknuma Palace
Evolve Back Resort
The Gateway Hotel
Windflower Resort
Alila Diwa
```

The frontend also exposes these properties through its selection menu.

This makes the application suitable as a demonstration of a **multi-property hotel/resort operations assistant**.

---

# 📊 Dashboard Concepts

The interface includes operational KPI cards for:

### 🗓️ Upcoming Appointments

Displays appointment-related operational information.

### 🛏️ Pending Cleaning Tasks

Represents room cleaning workload.

### 📦 Inventory Items

Represents inventory availability.

The frontend also contains JavaScript intended to retrieve dashboard statistics from:

```text
GET /dashboard-data
```

while the chatbot communicates through:

```text
POST /chatbot
```

The current repository therefore has a foundation for both **dashboard analytics** and **conversational querying**.

---

# 🧠 AI Architecture

The application uses Gemini in **two distinct stages**.

### Stage 1 — Query Generation

Gemini acts as a **natural-language-to-SQL translator**.

```text
User Question
      ↓
Gemini
      ↓
SQL Query
```

### Stage 2 — Response Generation

After the database returns rows, Gemini acts as a **data summarizer**.

```text
Database Results
      ↓
Gemini
      ↓
Business-Friendly Answer
```

This gives the system a two-stage architecture:

```text
                   ┌─────────────────────┐
                   │    USER QUESTION    │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │   GEMINI — STEP 1   │
                   │ Natural Language →  │
                   │       SQL           │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │       MYSQL         │
                   │  Execute SELECT     │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │    QUERY RESULTS    │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │   GEMINI — STEP 2   │
                   │ Data → Explanation  │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │  FINAL AI RESPONSE  │
                   └─────────────────────┘
```

The two-stage pattern is the central idea of the project.

---

# 🏗️ System Architecture

```mermaid
flowchart TD

    USER["👤 Hotel / Resort Staff"]

    subgraph FRONTEND["🖥️ Frontend"]
        UI["Resort Dashboard"]
        PROPERTY["Property Selector"]
        KPI["Operational KPI Cards"]
        CHAT["AI Chat Interface"]
        EXAMPLES["Example Questions"]
    end

    subgraph BACKEND["⚙️ FastAPI Backend"]
        API["FastAPI Application"]
        VALIDATE["Pydantic Request Validation"]
        SQLGEN["Gemini SQL Generation"]
        EXEC["MySQL Query Execution"]
        SUMMARY["Gemini Response Summarization"]
    end

    subgraph DATA["🗄️ MySQL"]
        PROPERTIES["properties"]
        USERS["users"]
        APPOINTMENTS["appointments"]
        INVENTORY["inventory"]
        CLEANING["cleaning_schedule"]
    end

    LLM["🤖 Google Gemini"]

    USER --> UI

    UI --> PROPERTY
    UI --> KPI
    UI --> CHAT
    UI --> EXAMPLES

    CHAT --> API
    API --> VALIDATE
    VALIDATE --> SQLGEN
    SQLGEN --> LLM
    LLM --> SQLGEN

    SQLGEN --> EXEC

    EXEC --> PROPERTIES
    EXEC --> USERS
    EXEC --> APPOINTMENTS
    EXEC --> INVENTORY
    EXEC --> CLEANING

    EXEC --> SUMMARY
    SUMMARY --> LLM
    LLM --> SUMMARY

    SUMMARY --> API
    API --> CHAT
    CHAT --> USER
```

---

# 🔄 End-to-End Request Flow

```text
┌─────────────────────────────────────────────────────────┐
│                    1. USER QUESTION                     │
│                                                         │
│ "What items are low in stock?"                         │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                 2. FRONTEND REQUEST                     │
│                                                         │
│ POST /chatbot                                            │
│ { "query": "What items are low in stock?" }            │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                   3. FASTAPI                            │
│                                                         │
│ Validate request using Pydantic                         │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                 4. GEMINI — SQL                         │
│                                                         │
│ Understand intent + database schema                     │
│ Generate read-only SELECT statement                     │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                     5. MYSQL                            │
│                                                         │
│ Execute generated SELECT query                          │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                  6. RESULT DATA                          │
│                                                         │
│ [{ item_name, quantity }, ...]                         │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                 7. GEMINI — SUMMARY                     │
│                                                         │
│ Convert raw rows into a concise response                │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                    8. USER                              │
│                                                         │
│ "Current stock includes ..."                            │
└─────────────────────────────────────────────────────────┘
```

---

# 🔬 Detailed AI Pipeline

## Step 1 — Query Understanding

The user's question is normalized:

```python
user_query = request.query.lower()
```

and sent to the SQL-generation function.

---

## Step 2 — Schema-Aware Prompting

Gemini receives the known database schema:

```text
properties
users
appointments
inventory
cleaning_schedule
```

along with explicit SQL-generation rules and examples.

This is important because the model is not asked to invent a database structure.

Instead:

```text
User Intent
    +
Known Database Schema
    +
SQL Rules
    +
Examples
        ↓
   Gemini
        ↓
 Valid SELECT Query
```

---

## Step 3 — SQL Sanitization

The backend removes accidental Markdown formatting from the model's output:

````python
re.sub(r"```(sql)?", "", sql_response.text, flags=re.IGNORECASE)
````

The purpose is to turn a model response into executable SQL text.

---

## Step 4 — Database Execution

The generated SQL is executed against MySQL using a dictionary cursor:

```python
pymysql.cursors.DictCursor
```

which makes returned rows easier to serialize and pass into the response-generation stage.

---

## Step 5 — Empty Result Handling

When no rows are returned, the system does not call the summarization stage.

Instead, it returns:

```text
"No relevant data found in the database."
```

This avoids generating a meaningless AI response when the database has no matching records.

---

## Step 6 — Result Summarization

If rows are returned, Gemini receives:

```text
User Query
+
Database Results
```

and is instructed to:

* Keep the answer simple
* Use only retrieved database information
* Avoid adding unrelated information
* Produce a professional response

This creates a second controlled AI stage after retrieval.

---

# 🗄️ Database Architecture

The repository includes a database initialization and sample-data script in:

```text
database_connection.py
```

The database is named:

```text
resort
```

The script creates the following main tables.

---

## 🏨 `properties`

Stores hotel/resort property information.

```text
properties
├── property_id
├── name
├── location
└── manager_id
```

The table is extended with a `manager_id` relationship to the users table.

---

## 👥 `users`

Stores:

* Administrators
* Managers
* Cleaners

Schema concepts include:

```text
users
├── user_id
├── name
├── email
├── password
├── role
├── property_id
└── created_at
```

Roles are represented as:

```text
admin
manager
cleaner
```

and users are associated with properties through foreign keys.

---

## 📅 `appointments`

Stores scheduled operational events.

```text
appointments
├── appointment_id
├── guest_name
├── room_number
├── property_id
├── service_type
├── scheduled_time
└── status
```

Supported service types include:

```text
check-in
check-out
cleaning
maintenance
```

and statuses include:

```text
pending
completed
canceled
```

---

## 📦 `inventory`

Stores property-level inventory.

```text
inventory
├── item_id
├── property_id
├── item_name
├── quantity
└── last_updated
```

The seeded data includes operational items such as:

```text
Vacuum Cleaner
Washing Machine
Mops and Buckets
Trash Bags
Toiletries
```

---

## 🧹 `cleaning_schedule`

Stores room-cleaning assignments.

```text
cleaning_schedule
├── schedule_id
├── room_number
├── property_id
├── assigned_to
├── scheduled_date
└── status
```

Supported cleaning statuses include:

```text
pending
in progress
completed
```

---

# 🔗 Database Relationship Model

```mermaid
erDiagram

    PROPERTIES {
        int property_id PK
        varchar name
        varchar location
        int manager_id FK
    }

    USERS {
        int user_id PK
        varchar name
        varchar email
        varchar password
        enum role
        int property_id FK
        timestamp created_at
    }

    APPOINTMENTS {
        int appointment_id PK
        varchar guest_name
        int room_number
        int property_id FK
        enum service_type
        datetime scheduled_time
        enum status
    }

    INVENTORY {
        int item_id PK
        int property_id FK
        varchar item_name
        int quantity
        timestamp last_updated
    }

    CLEANING_SCHEDULE {
        int schedule_id PK
        int room_number
        int property_id FK
        int assigned_to FK
        date scheduled_date
        enum status
    }

    PROPERTIES ||--o{ USERS : "has"
    PROPERTIES ||--o{ APPOINTMENTS : "contains"
    PROPERTIES ||--o{ INVENTORY : "owns"
    PROPERTIES ||--o{ CLEANING_SCHEDULE : "has"
    USERS ||--o{ CLEANING_SCHEDULE : "assigned"
    USERS ||--o| PROPERTIES : "manages"
```

---

# 🧩 Backend Architecture

The backend is intentionally lightweight.

```text
backend/
│
├── main.py
└── .env
```

The main FastAPI file contains:

```text
Environment Configuration
        ↓
Gemini Configuration
        ↓
FastAPI App
        ↓
CORS Middleware
        ↓
Database Connection
        ↓
Pydantic Request Model
        ↓
SQL Generation
        ↓
/chatbot Endpoint
```

The current repository keeps the implementation compact rather than splitting it into multiple services.

---

# 🌐 API

## `POST /chatbot`

Primary conversational endpoint.

### Request

```json
{
  "query": "Which staff members are on duty?"
}
```

### Response

```json
{
  "response": "The staff currently on duty are ..."
}
```

If there is no matching data:

```json
{
  "response": "No relevant data found in the database."
}
```

The endpoint is defined in `backend/main.py`.

---

# 🧪 Example Queries

The project is designed to answer questions across several operational domains.

### 👥 Staff

```text
Which staff members are on duty?
```

Potential generated SQL:

```sql
SELECT name, role
FROM users
WHERE on_duty = 1;
```

---

### 📅 Appointments

```text
Who is checking in today?
```

Conceptually:

```sql
SELECT guest_name, room_number
FROM appointments
WHERE DATE(scheduled_time) = CURDATE()
AND status = 'confirmed';
```

---

### 📦 Inventory

```text
What items are low in stock?
```

Conceptually:

```sql
SELECT item_name, quantity
FROM inventory
WHERE quantity < 10;
```

---

### 🧹 Cleaning

```text
What is the cleaning schedule for a specific property?
```

The model uses the provided `cleaning_schedule` schema and relationships to construct the appropriate retrieval query.

---

### 📈 Operational Questions

Examples shown directly in the frontend include:

```text
Who is the assigned manager for each property?

What are the email addresses of all managers?

What is the status of each scheduled appointment?

Which property has the lowest stock of a particular inventory item?

What is the cleaning schedule for a specific property?
```

---

# 🎨 Frontend Architecture

The frontend is a lightweight HTML/JavaScript application styled with **Tailwind CSS via CDN**.

Main UI sections:

```text
┌─────────────────────────────────────────────┐
│                  SIDEBAR                    │
│                                             │
│             Resort Dashboard               │
│             Select Property                │
│                                             │
├─────────────────────────────────────────────┤
│                                             │
│  Upcoming     Cleaning      Inventory       │
│  Appointments Tasks                         │
│                                             │
│                                             │
│                 CHATBOT                     │
│                                             │
│   User: What are the low-stock items?      │
│                                             │
│   Bot: ...                                 │
│                                             │
├─────────────────────────────────────────────┤
│              EXAMPLE QUESTIONS              │
└─────────────────────────────────────────────┘
```

The interface uses Tailwind utility classes for layout, cards, colors, spacing, and responsive behavior.

---

# 🔌 Frontend ↔ Backend Communication

The frontend communicates with the FastAPI backend over HTTP.

### Dashboard data

```text
GET http://127.0.0.1:8000/dashboard-data
```

### Chatbot

```text
POST http://127.0.0.1:8000/chatbot
```

The request body is:

```json
{
  "query": "your question"
}
```

The JavaScript then displays the returned response inside the chat panel.

---

# ⚙️ Technology Stack

| Layer                | Technology             | Purpose                        |
| -------------------- | ---------------------- | ------------------------------ |
| Programming Language | Python                 | Backend implementation         |
| API Framework        | FastAPI                | REST API                       |
| Validation           | Pydantic               | Request validation             |
| LLM                  | Google Gemini          | SQL generation + summarization |
| Database             | MySQL                  | Resort operational data        |
| DB Driver            | PyMySQL                | Database execution             |
| DB Setup             | mysql-connector-python | Schema/data initialization     |
| Frontend             | HTML                   | UI structure                   |
| Frontend Logic       | JavaScript             | API communication + chat       |
| Styling              | Tailwind CSS           | Dashboard UI                   |
| Configuration        | python-dotenv          | Environment variables          |
| Server               | Uvicorn                | FastAPI development server     |

These technologies are directly reflected in the repository's backend and frontend implementation.

---

# 📁 Project Structure

```text
Instant-AI-Powered-Assistant/
│
├── backend/
│   ├── main.py
│   ├── .env
│   └── __pycache__/
│
├── frontend/
│   ├── indexx.html
│   └── script.js
│
├── database_connection.py
│
├── .vscode/
│   └── settings.json
│
└── .history/
    └── ...
```

The `.history` directory contains editor/version-history snapshots and is not part of the application's runtime architecture.

---

# 🚀 Installation & Setup

## Prerequisites

Install:

* Python 3.10+
* MySQL Server
* MySQL Workbench *(optional)*
* Git
* A Google Gemini API key

---

# 1️⃣ Clone the Repository

```bash
git clone https://github.com/patilsharvari184/Instant-AI-Powered-Assistant.git

cd Instant-AI-Powered-Assistant
```

---

# 2️⃣ Create the MySQL Database

Open MySQL and create:

```sql
CREATE DATABASE resort;
```

---

# 3️⃣ Initialize the Database

The repository includes:

```text
database_connection.py
```

Run:

```bash
python database_connection.py
```

This script creates and seeds the core tables and sample operational data.

---

# 4️⃣ Configure Gemini

Create:

```text
backend/.env
```

Add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

The backend loads this environment variable at startup.

> Never commit a real API key to GitHub.

---

# 5️⃣ Configure MySQL Credentials

The current code expects local MySQL credentials equivalent to:

```text
Host: localhost
User: root
Password: root
Database: resort
```

These values are currently embedded in the code and should be moved to environment variables before production deployment.

---

# 6️⃣ Install Backend Dependencies

From the backend environment:

```bash
pip install fastapi
pip install uvicorn
pip install pymysql
pip install mysql-connector-python
pip install google-generativeai
pip install python-dotenv
```

---

# 7️⃣ Start the FastAPI Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

FastAPI's interactive API documentation is also available at:

```text
http://127.0.0.1:8000/docs
```

---

# 8️⃣ Open the Frontend

Open:

```text
frontend/indexx.html
```

in a browser.

The frontend is designed to call the backend at:

```text
http://127.0.0.1:8000
```

---

# 🔄 Local Development Setup

```text
             YOUR MACHINE
─────────────────────────────────────────

      Browser
         │
         ▼
 frontend/indexx.html
         │
         │ HTTP
         ▼
 ┌───────────────────┐
 │ FastAPI :8000     │
 │                   │
 │ /chatbot          │
 │ /dashboard-data   │
 └─────────┬─────────┘
           │
           ├──────────────► Google Gemini
           │
           ▼
      MySQL :3306
           │
           ▼
        resort DB
```

---

# 🧠 Prompt Engineering

One of the strongest parts of the implementation is the detailed SQL-generation prompt.

The prompt gives Gemini:

### Role

```text
You are an AI assistant for a hotel and resort management system.
```

### Rules

```text
Use only SELECT statements.
Follow the database schema.
Handle date expressions correctly.
Do not invent columns.
Return only SQL.
```

### Schema

```text
properties
users
appointments
inventory
cleaning_schedule
```

### Examples

The prompt contains multiple examples mapping natural-language questions to SQL.

This creates a **schema-aware few-shot prompting pattern**:

```text
Role
 +
Rules
 +
Schema
 +
Examples
 +
User Query
        ↓
      Gemini
        ↓
     SQL Query
```

---

# 🛡️ Data-Grounded Response Generation

After the SQL query is executed, the second Gemini prompt explicitly constrains the model:

```text
Only summarize the database data.
Do not add random information.
Keep the response simple and easy to understand.
```

This is a useful design choice because the model is being used primarily to **explain retrieved data**, rather than invent operational facts.

---

# 🧱 Important Engineering Concepts Demonstrated

This project demonstrates practical implementation of:

### Natural Language Interfaces

```text
Human Language
      ↓
Structured Query
```

### LLM-Based SQL Generation

```text
NL → LLM → SQL
```

### Schema-Aware Prompt Engineering

```text
Schema + Instructions + Examples → LLM
```

### Database Grounding

```text
Question
   ↓
Database Retrieval
   ↓
Answer
```

### AI-Assisted Business Intelligence

```text
Operational Data
      ↓
Conversational Interface
      ↓
Business Insight
```

---

# ⚠️ Current Security & Production Considerations

The repository is a strong prototype, but several areas should be hardened before production use.

## 1. Database Credentials

The current backend contains:

```text
root / root
```

directly in the source code.

This should be replaced with:

```env
DB_HOST=localhost
DB_USER=...
DB_PASSWORD=...
DB_NAME=resort
```

---

## 2. SQL Validation

Although the prompt tells Gemini to produce only `SELECT` statements, the application currently executes the generated SQL directly.

A stronger production architecture should include:

```text
Generated SQL
      ↓
SQL Parser / Validator
      ↓
Allow-list Tables
      ↓
Allow-list Operations
      ↓
Read-Only DB User
      ↓
Execute
```

This prevents prompt-generation errors from becoming database-level risks.

---

## 3. Database Permissions

The production database user should be granted only the permissions required for the application.

Ideally:

```text
AI Assistant DB User
        ↓
SELECT only
```

rather than full administrative privileges.

---

## 4. CORS

The current FastAPI application allows:

```python
allow_origins=["*"]
```

This is convenient during development, but production deployments should restrict origins to trusted frontend domains.

---

## 5. API Key Management

Gemini credentials should remain in environment variables and should never be hard-coded or exposed in source control.

The repository currently uses a placeholder `.env` value rather than an actual secret.

---

# 📈 Scalability Improvements

A production version could evolve from the current monolithic prototype into a more structured architecture:

```text
                       ┌────────────────┐
                       │    Frontend    │
                       └───────┬────────┘
                               │
                               ▼
                       ┌────────────────┐
                       │   API Gateway  │
                       └───────┬────────┘
                               │
             ┌─────────────────┼──────────────────┐
             │                 │                  │
             ▼                 ▼                  ▼
      Query Service      Analytics Service   Auth Service
             │
             ▼
        LLM Gateway
             │
      ┌──────┴──────┐
      ▼             ▼
   Gemini       Other LLM
      │
      ▼
 SQL Validator
      │
      ▼
 Read-Only DB
      │
      ▼
    MySQL
```

---

# 🔮 Future Enhancements

## 🤖 AI

* Support multiple LLM providers
* Automatic model fallback
* Function/tool calling
* Structured SQL output
* Query confidence scoring
* SQL explanation mode
* Conversational memory
* Follow-up questions using prior context
* Query rewriting

---

## 🔐 Security

* Read-only database user
* SQL parser/AST validation
* Table allow-list
* Column allow-list
* Rate limiting
* Authentication
* Role-based authorization
* API key rotation
* Audit logs

---

## 📊 Analytics

Add a real-time management dashboard for:

```text
Appointments
Cleaning
Inventory
Staff
Properties
```

with:

* Charts
* Trends
* Alerts
* Low-stock notifications
* Cleaning performance
* Appointment analytics

---

## 💬 Better Conversational UX

Future conversations could support:

```text
User:
Show tomorrow's appointments.

AI:
There are 8 appointments tomorrow.

User:
Which ones are check-ins?

AI:
There are 3 check-in appointments...
```

This would require conversational context and query-state management.

---

## ☁️ Deployment

Potential production deployment:

```text
Frontend
   ↓
Cloud Hosting / CDN
   ↓
API Service
   ↓
Containerized FastAPI
   ↓
Managed MySQL
   ↓
Gemini API
```

Potential platforms include:

* AWS
* Azure
* Google Cloud
* Render
* Railway
* Docker-based deployment

---

# 🧪 Testing Strategy

A stronger production implementation should test the system at several levels.

### SQL Generation Tests

```text
Question → Expected SQL semantics
```

### Database Tests

```text
Generated SQL → Expected rows
```

### Response Tests

```text
Rows → Expected answer characteristics
```

### Safety Tests

```text
"Delete all users"
        ↓
Should NOT generate executable DELETE SQL
```

### Regression Tests

Maintain a dataset of representative questions:

```text
Appointments
Inventory
Cleaning
Users
Properties
Date queries
Cross-property queries
No-result queries
Ambiguous queries
```

---

# 📊 Example Query Categories

| Category      | Example                              |
| ------------- | ------------------------------------ |
| Staff         | Who is on duty?                      |
| Managers      | Who manages each property?           |
| Appointments  | Show upcoming appointments           |
| Check-ins     | Who is checking in today?            |
| Inventory     | What items are low in stock?         |
| Cleaning      | What is today's cleaning schedule?   |
| Date Analysis | What happened yesterday?             |
| Property      | Which property has the lowest stock? |

---

# 💼 Business Value

The project demonstrates how an organization can put an **AI interface directly on top of structured operational data**.

Instead of forcing users to learn:

```text
SQL
+
Database Schema
+
Table Relationships
+
Date Functions
```

the system provides:

```text
Natural Language
        ↓
AI
        ↓
Operational Answer
```

### Potential business applications

* Hotel management systems
* Resort operations
* Property management
* Restaurant operations
* Retail inventory
* Healthcare administration
* Internal enterprise analytics

---

# 🏆 Project Highlights

### AI Engineering

* Natural-language-to-SQL generation
* Google Gemini integration
* Prompt engineering
* Schema-aware prompting
* Few-shot SQL examples
* Two-stage LLM pipeline

### Backend Engineering

* FastAPI REST API
* Pydantic request validation
* Async endpoint design
* MySQL connectivity
* CORS configuration
* Error handling

### Database Engineering

* Relational schema
* Foreign-key relationships
* Multi-property data
* Operational datasets
* Appointment management
* Inventory management
* Cleaning schedules

### Frontend Engineering

* Interactive dashboard
* Property selection
* KPI cards
* Chat interface
* Example questions
* JavaScript API integration
* Tailwind CSS UI

---

# 📌 Technical Architecture Summary

```text
┌─────────────────────────────────────────────────────────────┐
│                        USER                                 │
│                                                             │
│ "What items are low in stock?"                             │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND                                │
│             HTML + JavaScript + Tailwind                   │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               │ POST /chatbot
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                     FASTAPI                                │
│                                                             │
│               Pydantic Validation                          │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    GEMINI #1                               │
│                                                             │
│       Natural Language → Schema-Aware SQL                  │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      MYSQL                                 │
│                                                             │
│ Properties | Users | Appointments | Inventory | Cleaning   │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    QUERY RESULTS                            │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    GEMINI #2                               │
│                                                             │
│             Database Rows → AI Explanation                  │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    FINAL ANSWER                             │
│                                                             │
│       Clear • Concise • Database-Grounded                  │
└─────────────────────────────────────────────────────────────┘
```

---

# 🎤 Interview Explanation

### "Tell me about this project."

> **Instant AI-Powered Assistant is a conversational hotel and resort management system that lets users query operational data using natural language instead of SQL. I built the backend using FastAPI and MySQL and integrated Google Gemini as the reasoning layer.**
>
> **The core pipeline has two stages. First, Gemini receives the user's question along with the database schema, SQL rules, date-handling instructions, and examples, and generates a read-only SELECT query. The FastAPI backend executes that query against MySQL. Then the returned rows are sent to Gemini again, which converts the raw database output into a concise business-friendly response.**
>
> **The database contains properties, users, appointments, inventory, and cleaning schedules. I also built a lightweight Tailwind and JavaScript dashboard with property selection, operational KPI cards, example questions, and a chatbot interface.**
>
> **One important engineering consideration is security: although the current prompt restricts the LLM to SELECT statements, I would add SQL parsing, allow-listed tables and columns, and a dedicated read-only database user before deploying the system to production.**

---

# 📝 Resume-Ready Description

### Version 1 — ATS Friendly

> **Instant AI-Powered Assistant** — Built a natural-language hotel/resort data assistant using **FastAPI, MySQL, Google Gemini, JavaScript, and Tailwind CSS**. Implemented a two-stage LLM pipeline that converts user queries into schema-aware read-only SQL, executes the query against relational operational data, and summarizes returned results into concise natural-language responses. Designed database workflows for properties, users, appointments, inventory, and cleaning schedules.

### Version 2 — More Technical

> Developed an AI-powered **Text-to-SQL conversational assistant** for hotel/resort operations using **FastAPI, Google Gemini, MySQL, Pydantic, PyMySQL, JavaScript, and Tailwind CSS**. Engineered schema-aware prompting with SQL constraints, date-aware query generation, few-shot examples, database execution, empty-result handling, and a second LLM stage for grounded result summarization. Built an interactive dashboard for property selection, operational KPIs, example queries, and conversational data access.

---

# 🧠 Skills Demonstrated

```text
Python
FastAPI
REST APIs
Pydantic
Google Gemini
LLM Integration
Prompt Engineering
Text-to-SQL
Natural Language Processing
Schema-Aware Prompting
Few-Shot Prompting
MySQL
SQL
Database Design
Relational Databases
PyMySQL
JavaScript
HTML
Tailwind CSS
API Integration
CORS
Data Retrieval
AI-Assisted Analytics
```

---

# ⚡ What Makes the Project Interesting?

The project is not just:

```text
"Chatbot + LLM"
```

It demonstrates a more useful enterprise pattern:

```text
             Human Language
                   │
                   ▼
            Intent Understanding
                   │
                   ▼
             Structured Query
                   │
                   ▼
              Live Database
                   │
                   ▼
              Retrieved Data
                   │
                   ▼
            Natural-Language
               Explanation
```

That is the foundation of **conversational business intelligence**.

---

# 🚀 Future Vision

The current implementation can grow into a complete **AI Operations Copilot for Hospitality**:

```text
                    🏨 AI HOTEL COPILOT
                           │
          ┌────────────────┼─────────────────┐
          │                │                 │
          ▼                ▼                 ▼
     📅 Operations      📦 Inventory      🧹 Housekeeping
          │                │                 │
          └────────────────┼─────────────────┘
                           │
                           ▼
                    🤖 AI Assistant
                           │
             ┌─────────────┼─────────────┐
             ▼             ▼             ▼
          Insights       Alerts        Actions
```

The current Text-to-SQL assistant provides the foundation for that broader platform.

---

# 👩‍💻 Author

## Sharvari Patil

**AI/ML Engineer | Python Developer | Generative AI Enthusiast**

Interested in building practical systems involving:

**Generative AI · LLMs · RAG · Machine Learning · Python · FastAPI · AI Automation**

---

# ⭐ Project Summary

> **Instant AI-Powered Assistant turns hotel and resort databases into a conversational knowledge interface. Users ask questions in natural language, Gemini generates a schema-aware SQL query, MySQL provides the operational data, and Gemini converts the result into an understandable answer.**

### Core Pipeline

```text
💬 Ask
  ↓
🤖 Understand
  ↓
📝 Generate SQL
  ↓
🗄️ Query MySQL
  ↓
📊 Retrieve Data
  ↓
🤖 Summarize
  ↓
✅ Answer
```

---

## 🔗 Repository

**GitHub:** https://github.com/patilsharvari184/Instant-AI-Powered-Assistant
