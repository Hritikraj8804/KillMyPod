import os
import mysql.connector
from datetime import datetime
import time

def get_db_connection():
    # Read from env vars, fallback to hardcoded for local testing if needed
    host = os.environ.get('DB_HOST', 'db')
    user = os.environ.get('DB_USER', 'killmypod_user')
    password = os.environ.get('DB_PASSWORD', 'killmypod_pass')
    database = os.environ.get('DB_NAME', 'killmypod_db')

    try:
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4'
        )
        return connection
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def init_db():
    conn = get_db_connection()
    if not conn:
        print("Could not connect to database for initialization. Waiting for DB...")
        return
        
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INT AUTO_INCREMENT PRIMARY KEY,
            action VARCHAR(255) NOT NULL,
            status VARCHAR(50) NOT NULL,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    cursor.close()
    conn.close()

def log_event(action, status, message):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            query = "INSERT INTO events (action, status, message) VALUES (%s, %s, %s)"
            cursor.execute(query, (action, status, message))
            conn.commit()
            cursor.close()
        except Exception as e:
            print(f"Failed to log event: {e}")
        finally:
            conn.close()
    else:
        print(f"Fallback logger -> {action} | {status} | {message}")

def get_recent_events(limit=50):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT %s", (limit,))
            events = cursor.fetchall()
            cursor.close()
            # Convert datetime to string for JSON serialization
            for event in events:
                event['timestamp'] = event['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
            return events
        except Exception as e:
            print(f"Failed to get events: {e}")
            return []
        finally:
            conn.close()
    return []
