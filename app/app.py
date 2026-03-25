import os
import threading
import time
from flask import Flask, jsonify, render_template, request
from utils.db import get_db_connection, init_db, log_event, get_recent_events
import json
import socket

app = Flask(__name__)

# Global state to simulate failures
system_status = {
    "backend_down": False,
    "db_broken": False,
    "cpu_overload": False
}

hostname = socket.gethostname()

@app.before_request
def check_status():
    if system_status["backend_down"] and request.endpoint not in ['status', 'recover_backend']:
        return "Backend is currently DEAD 💀. DevOps forgot to pay the AWS bill.", 500
    if system_status["cpu_overload"] and request.endpoint not in ['status', 'recover_backend']:
        time.sleep(2) # simulate slowness

@app.route('/')
def index():
    return render_template('index.html', hostname=hostname)

@app.route('/kill-backend', methods=['POST'])
def kill_backend():
    system_status["backend_down"] = True
    log_event("kill-backend", "critical", "Backend killed intentionally by user. Oops.")
    return jsonify({"message": "Backend killed successfully. RIP 🪦."})

@app.route('/recover-backend', methods=['POST'])
def recover_backend():
    system_status["backend_down"] = False
    log_event("recover-backend", "healthy", "Backend recovered magically 🧙‍♂️.")
    return jsonify({"message": "Backend recovered! System is healing."})

@app.route('/overload', methods=['POST'])
def overload():
    log_event("overload", "warning", "CPU overload initiated. Hamster wheel spinning fast 🐹.")
    system_status["cpu_overload"] = True
    
    def cpu_hog():
        # Spin CPU for 15 seconds
        end_time = time.time() + 15
        while time.time() < end_time:
            pass
        system_status["cpu_overload"] = False
        log_event("overload-recovered", "healthy", "CPU cooled down 🧊.")
        
    threading.Thread(target=cpu_hog).start()
    return jsonify({"message": "Overloading CPU... Please hold on to your pods."})

@app.route('/break-db', methods=['POST'])
def break_db():
    system_status["db_broken"] = True
    log_event("break-db", "critical", "Database connection severed ✂️. Little Bobby Tables strikes again.")
    # Automatically recover after 20 seconds to simulate self-healing via k8s or reconnects
    def heal_db():
        time.sleep(20)
        system_status["db_broken"] = False
        log_event("recover-db", "healthy", "Database connection restored 🔌.")
        
    threading.Thread(target=heal_db).start()
    return jsonify({"message": "Database broken! It will auto-recover in 20 seconds."})

@app.route('/status', methods=['GET'])
def status():
    # Return JSON status for frontend
    overall_status = "Healthy"
    color = "green"
    
    if system_status["backend_down"]:
        overall_status = "Backend Down"
        color = "red"
    elif system_status["db_broken"]:
        overall_status = "Database Broken"
        color = "red"
    elif system_status["cpu_overload"]:
        overall_status = "High Load"
        color = "orange"
        
    return jsonify({
        "status": overall_status,
        "color": color,
        "details": system_status
    })

@app.route('/logs', methods=['GET'])
def logs():
    if system_status["db_broken"]:
        return jsonify([{"timestamp": "", "action": "DB Error", "status": "critical", "message": "Cannot fetch logs: DB is broken! Wait for it to recover."}])
    events = get_recent_events()
    return jsonify(events)

@app.route('/metrics', methods=['GET'])
def metrics():
    # Basic metrics hook for Prometheus integration (mocked)
    return jsonify({
        "requests_total": 4200,
        "errors_total": 69,
        "status": "up"
    })

@app.route('/healthz', methods=['GET'])
def health_check():
    # Liveness probe endpoint
    if system_status["backend_down"]:
        return "Unhealthy", 500
    if system_status["db_broken"]:
        # The app might still be alive and able to serve static pages, but we fail liveness to simulate a crash
        pass 
    return "OK", 200

@app.route('/readyz', methods=['GET'])
def readiness_check():
    # Readiness probe endpoint
    if system_status["backend_down"]:
        return "Not Ready", 500
    if system_status["db_broken"]:
        # If DB is required to serve traffic, return 500 to stop getting traffic
        return "DB Down", 500
    return "Ready", 200

if __name__ == '__main__':
    # Initialize DB schema if not exists
    # Sleep to allow DB container to start up in Docker Compose
    time.sleep(2)
    init_db()
    # Adding a starting log
    log_event("startup", "healthy", "Pod starting up fresh and clean 🌱.")
    # Flask app start
    app.run(host='0.0.0.0', port=5000)
