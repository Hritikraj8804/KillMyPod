import os
import threading
import time
from flask import Flask, jsonify, render_template, request
from utils.db import get_db_connection, init_db, log_event, get_recent_events
import json
import socket
import random

app = Flask(__name__)

# Global state to simulate failures
system_status = {
    "backend_down": False,
    "db_broken": False,
    "cpu_overload": False,
    "memory_leak": False
}

hostname = socket.gethostname()

@app.before_request
def check_status():
    if system_status["backend_down"] and request.endpoint not in ['status', 'recover_backend']:
        return "🔥 500 INTERNAL SERVER ERROR 🔥\nSomeone deployed on Friday. The DevOps team is crying.", 500
    if system_status["cpu_overload"] and request.endpoint not in ['status', 'recover_backend']:
        time.sleep(random.uniform(1.5, 3.0)) # simulate severe lag

@app.route('/')
def index():
    return render_template('index.html', hostname=hostname)

@app.route('/kill-backend', methods=['POST'])
def kill_backend():
    system_status["backend_down"] = True
    log_event("friday-deploy", "critical", "Pushed to main at 4:59 PM on Friday. Production is burning 🔥.")
    return jsonify({"message": "Backend killed! Rip production."})

@app.route('/recover-backend', methods=['POST'])
def recover_backend():
    system_status["backend_down"] = False
    log_event("coffee-driven-dev", "healthy", "Senior Dev finished their coffee and fixed the outage ☕.")
    return jsonify({"message": "Backend recovered! System is healing."})

@app.route('/overload', methods=['POST'])
def overload():
    log_event("crypto-mining", "warning", "Intern deployed a Dogecoin miner to the Kubernetes cluster 🐕.")
    system_status["cpu_overload"] = True
    
    def cpu_hog():
        end_time = time.time() + 15
        while time.time() < end_time:
            pass
        system_status["cpu_overload"] = False
        log_event("auto-scale", "healthy", "Horizontal Pod Autoscaler kicked in! CPU cooled down 🧊.")
        
    threading.Thread(target=cpu_hog).start()
    return jsonify({"message": "Overloading CPU... It's getting hot in here."})

@app.route('/break-db', methods=['POST'])
def break_db():
    system_status["db_broken"] = True
    log_event("drop-tables", "critical", "Someone ran 'DROP TABLE users;' in production 💥. It's always DNS, except when it's the DB.")
    
    def heal_db():
        time.sleep(20)
        system_status["db_broken"] = False
        log_event("db-restored", "healthy", "DB restored from yesterday's snapshot. We lost some data, but we're alive 📈.")
        
    threading.Thread(target=heal_db).start()
    return jsonify({"message": "Database broken! Recoving from backup in 20 seconds..."})

@app.route('/memory-leak', methods=['POST'])
def memory_leak():
    system_status["memory_leak"] = True
    log_event("oom-kill", "critical", "Found a Memory Leak! Java heap space is crying right now ☕.")
    
    def leak():
        fake_memory = []
        for _ in range(50):
            time.sleep(0.3)
            fake_memory.append(" " * 10**6) # allocating fake memory
        system_status["memory_leak"] = False
        log_event("oom-reclaimed", "healthy", "K8s OOMKiller destroyed the pod. Memory freed 💀 -> 🟢.")
        
    threading.Thread(target=leak).start()
    return jsonify({"message": "Memory Leak initiated. Watch the RAM go BRRR."})

@app.route('/status', methods=['GET'])
def status():
    overall_status = "Healthy"
    color = "green"
    
    if system_status["backend_down"]:
        overall_status = "Backend Down (Friday Deploy)"
        color = "red"
    elif system_status["db_broken"]:
        overall_status = "DB Dropped (Oops)"
        color = "red"
    elif system_status["memory_leak"]:
        overall_status = "OOM Warning (Memory Leak)"
        color = "orange"
    elif system_status["cpu_overload"]:
        overall_status = "High Load (Mining Crypto)"
        color = "orange"
        
    return jsonify({
        "status": overall_status,
        "color": color,
        "details": system_status
    })

@app.route('/logs', methods=['GET'])
def logs():
    if system_status["db_broken"]:
        return jsonify([{"timestamp": "", "action": "DB ERROR", "status": "critical", "message": "Can't reach MySQL. The DB admin is currently hyperventilating."}])
    events = get_recent_events()
    return jsonify(events)

@app.route('/metrics', methods=['GET'])
def metrics():
    return jsonify({
        "requests_total": 4200,
        "errors_total": 69,
        "status": "up"
    })

@app.route('/healthz', methods=['GET'])
def health_check():
    if system_status["backend_down"]:
        return "Unhealthy", 500
    return "OK", 200

@app.route('/readyz', methods=['GET'])
def readiness_check():
    if system_status["backend_down"]:
        return "Not Ready", 500
    if system_status["db_broken"]:
        return "DB Down", 500
    return "Ready", 200

if __name__ == '__main__':
    time.sleep(2)
    init_db()
    log_event("pod-start", "healthy", "Pod started successfully. Ready to serve packets 🚀.")
    app.run(host='0.0.0.0', port=5000)
