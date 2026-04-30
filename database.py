import sqlite3
from contextlib import contextmanager

DATABASE_URL = "library.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE_URL)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT,
                is_admin INTEGER DEFAULT 0
            )
        ''')
        # Books table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT UNIQUE,
                quantity INTEGER DEFAULT 1,
                available INTEGER DEFAULT 1
            )
        ''')
        # Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                book_id INTEGER,
                action TEXT,
                date TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(book_id) REFERENCES books(id)
            )
        ''')
        
        # Insert admin if not exists
        cursor.execute("SELECT * FROM users WHERE username = 'admin'")
        if not cursor.fetchone():
            from passlib.hash import pbkdf2_sha256
            hashed = pbkdf2_sha256.hash("admin123")
            cursor.execute("INSERT INTO users (username, password, full_name, is_admin) VALUES (?,?,?,?)",
                           ('admin', hashed, 'Administrator', 1))
        
        # Insert sample books (if table empty)
        cursor.execute("SELECT COUNT(*) FROM books")
        if cursor.fetchone()[0] == 0:
            sample_books = [
                ("The 5 AM Club", "Robin Sharma", "9781443456623", 3),
                ("12 Rules for Life", "Jordan Peterson", "9780345816023", 2),
                ("Atomic Habits", "James Clear", "9780735211292", 5),
                ("How to Win Friends and Influence People", "Dale Carnegie", "9780671027032", 4),
                ("Discipline Is Destiny", "Ryan Holiday", "9780593187846", 2),
                ("Deep Work", "Cal Newport", "9781455586691", 3)
            ]
            for title, author, isbn, qty in sample_books:
                cursor.execute("INSERT INTO books (title, author, isbn, quantity, available) VALUES (?,?,?,?,?)",
                               (title, author, isbn, qty, qty))
        
        # Insert a demo normal user if not exists: username: demo, password: demo123
        cursor.execute("SELECT * FROM users WHERE username = 'demo'")
        if not cursor.fetchone():
            from passlib.hash import pbkdf2_sha256
            hashed_demo = pbkdf2_sha256.hash("demo123")
            cursor.execute("INSERT INTO users (username, password, full_name, is_admin) VALUES (?,?,?,?)",
                           ('demo', hashed_demo, 'Demo User', 0))
            demo_user_id = cursor.lastrowid
            
            # Give demo user 3 borrow transactions (on books 1, 3, 5)
            import datetime
            now = datetime.datetime.now().isoformat()
            # Borrow book id 1 (The 5 AM Club)
            cursor.execute("UPDATE books SET available = available - 1 WHERE id = 1")
            cursor.execute("INSERT INTO transactions (user_id, book_id, action, date) VALUES (?,?,?,?)",
                           (demo_user_id, 1, "borrow", now))
            # Borrow book id 3 (Atomic Habits)
            cursor.execute("UPDATE books SET available = available - 1 WHERE id = 3")
            cursor.execute("INSERT INTO transactions (user_id, book_id, action, date) VALUES (?,?,?,?)",
                           (demo_user_id, 3, "borrow", now))
            # Borrow book id 5 (Discipline Is Destiny)
            cursor.execute("UPDATE books SET available = available - 1 WHERE id = 5")
            cursor.execute("INSERT INTO transactions (user_id, book_id, action, date) VALUES (?,?,?,?)",
                           (demo_user_id, 5, "borrow", now))
        
        conn.commit()
# Call this when app starts
init_db()