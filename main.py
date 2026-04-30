from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from database import get_db
from auth import hash_password, verify_password, create_session_token, get_current_user
import datetime
import os
import traceback

app = FastAPI()

# Create static folder if needed
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


templates = Jinja2Templates(directory="templates")
print("DEBUG templates:", templates, type(templates))
# ---------- Helper functions ----------
def get_user_by_id(user_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return cursor.fetchone()

def get_all_books():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books")
        return cursor.fetchall()

# ---------- Public routes ----------
@app.get("/")
def home(request: Request):
    try:
        user_id = get_current_user(request)
        if user_id:
            return RedirectResponse("/dashboard", status_code=302)
        return templates.TemplateResponse("index.html", {"request": request})
    except Exception as e:
        print(f"ERROR in home: {str(e)}")
        print(traceback.format_exc())
        return {"error": str(e)}

@app.get("/login")
def login_page(request: Request):
    try:
        return templates.TemplateResponse("login.html", {"request": request})
    except Exception as e:
        print(f"ERROR in login_page: {str(e)}")
        return {"error": str(e)}

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        if not user or not verify_password(password, user["password"]):
            return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})
        token = create_session_token(user["id"])
        response = RedirectResponse("/dashboard", status_code=302)
        response.set_cookie(key="session", value=token, httponly=True)
        return response

@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
def register(request: Request, username: str = Form(...), password: str = Form(...), full_name: str = Form(...)):
    with get_db() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password, full_name) VALUES (?,?,?)",
                           (username, hash_password(password), full_name))
            conn.commit()
            return RedirectResponse("/login", status_code=302)
        except:
            return templates.TemplateResponse("register.html", {"request": request, "error": "Username already exists"})

@app.get("/logout")
def logout():
    response = RedirectResponse("/", status_code=302)
    response.delete_cookie("session")
    return response

# ---------- Protected routes ----------
@app.get("/dashboard")
def dashboard(request: Request):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    user = get_user_by_id(user_id)
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE user_id = ? AND action = 'borrow'", (user_id,))
        borrowed_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM books")
        total_books = cursor.fetchone()[0]
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "borrowed_count": borrowed_count,
        "total_books": total_books
    })

@app.get("/books")
def list_books(request: Request):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    books = get_all_books()
    return templates.TemplateResponse("books.html", {"request": request, "books": books})

@app.get("/borrow/{book_id}")
def borrow_book(request: Request, book_id: int):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT available, title FROM books WHERE id = ?", (book_id,))
        book = cursor.fetchone()
        if not book or book["available"] <= 0:
            return RedirectResponse("/books?error=Not+available", status_code=302)
        cursor.execute("UPDATE books SET available = available - 1 WHERE id = ?", (book_id,))
        cursor.execute("INSERT INTO transactions (user_id, book_id, action, date) VALUES (?,?,?,?)",
                       (user_id, book_id, "borrow", datetime.datetime.now().isoformat()))
        conn.commit()
    return RedirectResponse("/transactions", status_code=302)

@app.get("/return/{transaction_id}")
def return_book(request: Request, transaction_id: int):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT book_id FROM transactions WHERE id = ? AND user_id = ? AND action = 'borrow'",
                       (transaction_id, user_id))
        trans = cursor.fetchone()
        if not trans:
            return RedirectResponse("/transactions?error=Invalid", status_code=302)
        book_id = trans["book_id"]
        cursor.execute("UPDATE books SET available = available + 1 WHERE id = ?", (book_id,))
        cursor.execute("INSERT INTO transactions (user_id, book_id, action, date) VALUES (?,?,?,?)",
                       (user_id, book_id, "return", datetime.datetime.now().isoformat()))
        conn.commit()
    return RedirectResponse("/transactions", status_code=302)

@app.get("/transactions")
def my_transactions(request: Request):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.id, t.action, t.date, b.title, b.author
            FROM transactions t
            JOIN books b ON t.book_id = b.id
            WHERE t.user_id = ?
            ORDER BY t.date DESC
        ''', (user_id,))
        transactions = cursor.fetchall()
    return templates.TemplateResponse("transactions.html", {"request": request, "transactions": transactions})

# ---------- Admin routes ----------
@app.get("/admin/add-book")
def add_book_page(request: Request):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    user = get_user_by_id(user_id)
    if not user["is_admin"]:
        return RedirectResponse("/dashboard", status_code=302)
    return templates.TemplateResponse("add_book.html", {"request": request})

@app.post("/admin/add-book")
def add_book(request: Request, title: str = Form(...), author: str = Form(...), isbn: str = Form(...), quantity: int = Form(...)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    user = get_user_by_id(user_id)
    if not user["is_admin"]:
        return RedirectResponse("/dashboard", status_code=302)
    with get_db() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO books (title, author, isbn, quantity, available) VALUES (?,?,?,?,?)",
                           (title, author, isbn, quantity, quantity))
            conn.commit()
        except:
            return templates.TemplateResponse("add_book.html", {"request": request, "error": "ISBN already exists"})
    return RedirectResponse("/books", status_code=302)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)