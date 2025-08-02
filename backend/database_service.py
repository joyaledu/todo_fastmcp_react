from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from database_config import get_db
from database_models import User, Todo
from models import UserInDB, TodoCreate, TodoUpdate
from fastapi import Depends

class DatabaseService:
    def __init__(self, db: Session = Depends(get_db)):
        self.db = db

    def create_user(self, user: UserInDB) -> bool:
        try:
            db_user = User(
                username=user.username,
                hashed_password=user.hashed_password
            )
            self.db.add(db_user)
            self.db.commit()
            return True
        except Exception:
            self.db.rollback()
            return False

    def get_user(self, username: str) -> Optional[UserInDB]:
        db_user = self.db.query(User).filter(User.username == username).first()
        if db_user:
            return UserInDB(
                username=db_user.username,
                hashed_password=db_user.hashed_password,
                created_at=db_user.created_at
            )
        return None

    def get_todos(self, owner: str) -> List[Todo]:
        db_todos = self.db.query(Todo).filter(Todo.owner == owner).order_by(Todo.created_at.desc()).all()
        return [
            Todo(
                id=db_todo.id,
                title=db_todo.title,
                description=db_todo.description,
                completed=db_todo.completed,
                priority=db_todo.priority,
                owner=db_todo.owner,
                created_at=db_todo.created_at.isoformat(),
                updated_at=db_todo.updated_at.isoformat()
            )
            for db_todo in db_todos
        ]

    def create_todo(self, todo: TodoCreate, owner: str) -> Todo:
        db_todo = Todo(
            title=todo.title,
            description=todo.description,
            completed=todo.completed,
            priority=todo.priority,
            owner=owner
        )
        self.db.add(db_todo)
        self.db.commit()
        self.db.refresh(db_todo)
        
        return Todo(
            id=db_todo.id,
            title=db_todo.title,
            description=db_todo.description,
            completed=db_todo.completed,
            priority=db_todo.priority,
            owner=db_todo.owner,
            created_at=db_todo.created_at.isoformat(),
            updated_at=db_todo.updated_at.isoformat()
        )

    def update_todo(self, todo_id: int, todo_update: TodoUpdate, owner: str) -> Optional[Todo]:
        db_todo = self.db.query(Todo).filter(Todo.id == todo_id, Todo.owner == owner).first()
        if not db_todo:
            return None

        # Update fields
        update_data = todo_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_todo, field, value)

        self.db.commit()
        self.db.refresh(db_todo)

        return Todo(
            id=db_todo.id,
            title=db_todo.title,
            description=db_todo.description,
            completed=db_todo.completed,
            priority=db_todo.priority,
            owner=db_todo.owner,
            created_at=db_todo.created_at.isoformat(),
            updated_at=db_todo.updated_at.isoformat()
        )

    def get_todo_by_id(self, todo_id: int, owner: str) -> Optional[Todo]:
        db_todo = self.db.query(Todo).filter(Todo.id == todo_id, Todo.owner == owner).first()
        if db_todo:
            return Todo(
                id=db_todo.id,
                title=db_todo.title,
                description=db_todo.description,
                completed=db_todo.completed,
                priority=db_todo.priority,
                owner=db_todo.owner,
                created_at=db_todo.created_at.isoformat(),
                updated_at=db_todo.updated_at.isoformat()
            )
        return None

    def delete_todo(self, todo_id: int, owner: str) -> bool:
        db_todo = self.db.query(Todo).filter(Todo.id == todo_id, Todo.owner == owner).first()
        if db_todo:
            self.db.delete(db_todo)
            self.db.commit()
            return True
        return False 