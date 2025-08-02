from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from datetime import timedelta
import os

from config import settings
from models import UserCreate, Token, TodoCreate, TodoUpdate, Todo, UserInDB
from auth import get_password_hash, verify_password, create_access_token, get_current_user
from database_service import DatabaseService
from database_config import get_db
from database_models import Base
from database_config import engine

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Todo API",
    description="A modern todo application with JWT authentication",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://frontend:80"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.get("/")
async def root():
    return {"message": "Welcome to Todo API v2.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "2.0.0"}

@app.post("/register", response_model=dict)
async def register(user: UserCreate, db_service: DatabaseService = Depends()):
    # Check if user already exists
    existing_user = db_service.get_user(user.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Create new user with hashed password
    hashed_password = get_password_hash(user.password)
    user_in_db = UserInDB(
        username=user.username,
        hashed_password=hashed_password
    )
    
    success = db_service.create_user(user_in_db)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create user"
        )
    
    return {"message": "User registered successfully"}

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db_service: DatabaseService = Depends()):
    user = db_service.get_user(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@app.get("/todos", response_model=list[Todo])
async def get_todos(current_user: str = Depends(get_current_user), db_service: DatabaseService = Depends()):
    return db_service.get_todos(current_user)

@app.post("/todos", response_model=Todo)
async def create_todo(
    todo: TodoCreate,
    current_user: str = Depends(get_current_user),
    db_service: DatabaseService = Depends()
):
    return db_service.create_todo(todo, current_user)

@app.get("/todos/{todo_id}", response_model=Todo)
async def get_todo(
    todo_id: int,
    current_user: str = Depends(get_current_user),
    db_service: DatabaseService = Depends()
):
    todo = db_service.get_todo_by_id(todo_id, current_user)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    return todo

@app.put("/todos/{todo_id}", response_model=Todo)
async def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    current_user: str = Depends(get_current_user),
    db_service: DatabaseService = Depends()
):
    updated_todo = db_service.update_todo(todo_id, todo_update, current_user)
    if not updated_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    return updated_todo

@app.delete("/todos/{todo_id}")
async def delete_todo(
    todo_id: int,
    current_user: str = Depends(get_current_user),
    db_service: DatabaseService = Depends()
):
    success = db_service.delete_todo(todo_id, current_user)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    return {"message": "Todo deleted successfully"}

# Serve static files for production
if os.path.exists(os.path.join(os.path.dirname(__file__), "../frontend/build")):
    app.mount("/", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "../frontend/build"), html=True), name="static")
