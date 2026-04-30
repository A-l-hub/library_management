# Library Management System

A web-based Library Management System built with FastAPI and SQLite. It supports user authentication, book borrowing and returning, transaction history, and an admin panel for managing the book catalogue.

---

## Features

- User registration and login with secure password hashing
- Session-based authentication using signed cookies
- Browse available books with real-time availability status
- Borrow and return books with automatic inventory tracking
- Personal transaction history for each user
- Admin panel for adding new books to the catalogue
- Pre-seeded database with sample books and demo accounts

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI |
| Templating Engine | Jinja2 |
| Database | SQLite (via Python `sqlite3`) |
| Authentication | `itsdangerous` (signed session tokens) |
| Password Hashing | `passlib` (pbkdf2_sha256) |
| Server | Uvicorn |
| Frontend | HTML, CSS (Jinja2 templates) |

---

## Installation

### Prerequisites

- Python 3.10 or higher
- Git

### Steps

**1. Clone the repository**

```bash
git clone https://github.com/your-username/library-management.git
cd library-management
```

**2. Create and activate a virtual environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

---

## Running the Server

```bash
uvicorn main:app --reload
```

The server will start at:

```
http://127.0.0.1:8000
```

---

## Accessing the Application

Open your browser and navigate to `http://127.0.0.1:8000`.

The database is automatically initialised on first run with sample books and the following pre-seeded accounts:

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `admin123` |
| Regular User | `demo` | `demo123` |

> **Note:** It is strongly recommended to change the default passwords and update the `SECRET_KEY` in `auth.py` before deploying to a production environment.

---

## Project Structure

```
library_management/
├── main.py            # Application routes and logic
├── database.py        # Database initialisation and connection
├── auth.py            # Authentication and session management
├── models.py          # Pydantic models
├── templates/         # Jinja2 HTML templates
├── static/            # CSS and static assets
├── requirements.txt   # Pinned dependencies
└── README.md
```

---

## License

This project is open source and available under the [MIT License](LICENSE).