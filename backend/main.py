from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import psycopg2
import redis
import os
import signal
import sys
import json

app = FastAPI()

# Wymaganie 7: Konfiguracja i sekrety - Dane niepoufne są przekazywane przez zmienne środowiskowe.
DB_USER = os.getenv("POSTGRES_USER", "admin")
DB_NAME = os.getenv("POSTGRES_DB", "tasksdb")
REDIS_HOST = os.getenv("REDIS_HOST", "cache")

# Wymaganie 7: Konfiguracja i sekrety - Hasła nie są hardkodowane w kodzie ani w Dockerfile. Preferowane użycie Docker Compose secrets.
with open('/run/secrets/db_password', 'r') as f:
    DB_PASSWORD = f.read().strip()

conn = None
redis_client = None

def init_db():
    global conn, redis_client
    conn = psycopg2.connect(
        dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host="db"
    )
    cursor = conn.cursor()
    
    # Wymaganie 15: Minimalna funkcjonalność aplikacji - Aplikacja ma jeden główny zasób biznesowy, np. zadania.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title VARCHAR(255) NOT NULL
        )
    """)
    conn.commit()
    cursor.close()
    
    # Wymaganie 17: Cache, kolejka albo worker - Projekt zawiera jeden dodatkowy komponent wspierający aplikację: Redis.
    redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

@app.on_event("startup")
def startup_event():
    init_db()

# Wymaganie 13: Graceful shutdown - Backend obsługuje zamknięcie procesu i domyka połączenia do bazy/cache.
@app.on_event("shutdown")
def shutdown_event():
    if conn:
        conn.close()
    if redis_client:
        redis_client.close()

def receive_signal(signum, frame):
    sys.exit(0)
signal.signal(signal.SIGTERM, receive_signal)

class Task(BaseModel):
    title: str

# Wymaganie 15: Minimalna funkcjonalność aplikacji - Musi obsługiwać co najmniej (...) endpoint /health.
@app.get("/health")
def health():
    try:
        redis_client.ping()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail="Service Unhealthy")

# Wymaganie 15: Minimalna funkcjonalność aplikacji - Musi obsługiwać co najmniej dodanie danych.
@app.post("/tasks")
def add_task(task: Task):
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tasks (title) VALUES (%s) RETURNING id", (task.title,))
    task_id = cursor.fetchone()[0]
    conn.commit()
    cursor.close()
    
    redis_client.delete("tasks_list")
    return {"id": task_id, "title": task.title}

# Wymaganie 15: Minimalna funkcjonalność aplikacji - Musi obsługiwać co najmniej (...) odczyt listy danych.
@app.get("/tasks")
def get_tasks():
    # Wymaganie 17: Cache, kolejka albo worker - Musi być jasny dowód działania, np. nagłówek cache.
    cached_tasks = redis_client.get("tasks_list")
    if cached_tasks:
        # Źródło 'cache' udowadnia działanie Redisa
        return {"source": "cache", "data": json.loads(cached_tasks)}
    
    cursor = conn.cursor()
    cursor.execute("SELECT id, title FROM tasks")
    rows = cursor.fetchall()
    cursor.close()
    
    tasks = [{"id": r[0], "title": r[1]} for r in rows]
    redis_client.setex("tasks_list", 60, json.dumps(tasks))
    
    return {"source": "database", "data": tasks}