import sqlite3
from typing import List, Optional
from datetime import datetime
from models import UserInDB, Todo, TodoCreate, TodoUpdate

class Database:
    def __init__(self, db_path: str = "todos.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    hashed_password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    completed BOOLEAN DEFAULT FALSE,
                    priority TEXT DEFAULT 'medium',
                    owner TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (owner) REFERENCES users (username)
                )
            """)
            conn.commit()
    
    def create_user(self, user: UserInDB) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO users (username, hashed_password) VALUES (?, ?)",
                    (user.username, user.hashed_password)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False
    
    def get_user(self, username: str) -> Optional[UserInDB]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT username, hashed_password, created_at FROM users WHERE username = ?",
                (username,)
            )
            row = cursor.fetchone()
            if row:
                return UserInDB(
                    username=row[0],
                    password="",  # We don't return the actual password
                    hashed_password=row[1],
                    created_at=datetime.fromisoformat(row[2])
                )
            return None
    
    def get_todos(self, owner: str) -> List[Todo]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """SELECT id, title, description, completed, priority, owner, created_at, updated_at 
                   FROM todos WHERE owner = ? ORDER BY created_at DESC""",
                (owner,)
            )
            return [
                Todo(
                    id=row[0],
                    title=row[1],
                    description=row[2],
                    completed=bool(row[3]),
                    priority=row[4],
                    owner=row[5],
                    created_at=datetime.fromisoformat(row[6]),
                    updated_at=datetime.fromisoformat(row[7])
                )
                for row in cursor.fetchall()
            ]
    
    def create_todo(self, todo: TodoCreate, owner: str) -> Todo:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """INSERT INTO todos (title, description, completed, priority, owner) 
                   VALUES (?, ?, ?, ?, ?)""",
                (todo.title, todo.description, todo.completed, todo.priority, owner)
            )
            todo_id = cursor.lastrowid
            conn.commit()
            
            return Todo(
                id=todo_id,
                title=todo.title,
                description=todo.description,
                completed=todo.completed,
                priority=todo.priority,
                owner=owner,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
    
    def update_todo(self, todo_id: int, todo_update: TodoUpdate, owner: str) -> Optional[Todo]:
        with sqlite3.connect(self.db_path) as conn:
            # Check if todo exists and belongs to owner
            cursor = conn.execute(
                "SELECT id FROM todos WHERE id = ? AND owner = ?",
                (todo_id, owner)
            )
            if not cursor.fetchone():
                return None
            
            # Build update query dynamically
            update_fields = []
            values = []
            for field, value in todo_update.dict(exclude_unset=True).items():
                if value is not None:
                    update_fields.append(f"{field} = ?")
                    values.append(value)
            
            if not update_fields:
                return None
            
            update_fields.append("updated_at = ?")
            values.extend([datetime.utcnow().isoformat(), todo_id, owner])
            
            conn.execute(
                f"UPDATE todos SET {', '.join(update_fields)} WHERE id = ? AND owner = ?",
                values
            )
            conn.commit()
            
            # Return updated todo
            return self.get_todo_by_id(todo_id, owner)
    
    def get_todo_by_id(self, todo_id: int, owner: str) -> Optional[Todo]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """SELECT id, title, description, completed, priority, owner, created_at, updated_at 
                   FROM todos WHERE id = ? AND owner = ?""",
                (todo_id, owner)
            )
            row = cursor.fetchone()
            if row:
                return Todo(
                    id=row[0],
                    title=row[1],
                    description=row[2],
                    completed=bool(row[3]),
                    priority=row[4],
                    owner=row[5],
                    created_at=datetime.fromisoformat(row[6]),
                    updated_at=datetime.fromisoformat(row[7])
                )
            return None
    
    def delete_todo(self, todo_id: int, owner: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "DELETE FROM todos WHERE id = ? AND owner = ?",
                (todo_id, owner)
            )
            conn.commit()
            return cursor.rowcount > 0

# Global database instance
db = Database() 