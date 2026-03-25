# 💀 KillMyPod: Kill Your Own App Simulator

A Dev-Ops-focused, production-like web application built with Flask and MySQL, designed to practice Chaos Engineering and system observability.

## 🌟 Features

- **Chaos Engineering**: Trigger simulated infrastructure failures like crashing the backend, overloading CPU, or breaking the database directly from UI.
- **Dynamic Observability**: View live real-time logs and system health statuses.
- **Production-Ready Hooks**: `healthz`, `readyz`, and `metrics` endpoints.
- **Containerized**: `Dockerfile` and `docker-compose` included for easy local testing.
- **Kubernetes Ready**: Complete YAML manifests for deploying to a local Minikube or cloud Kubernetes cluster.

---

## 🚀 How to Run Locally

### 1. Using Docker Compose
This is the easiest way to launch the simulator.

```bash
docker-compose up --build
```
- Access the web interface at `http://localhost:5000`
- Click the "Kill Backend" or "Break Database" buttons to see how the system handles it!

### 2. Deploying to Kubernetes (Minikube / Kind)

Make sure you have a local Kubernetes cluster running and `kubectl` configured.

```bash
# 1. Apply the ConfigMap (DB init scripts) FIRST
kubectl apply -f k8s/configmap.yaml

# 2. Deploy the database and the web backend
kubectl apply -f k8s/deployment.yaml

# 3. Create Services to expose the pods
kubectl apply -f k8s/service.yaml

# 4. Optional: Create the Ingress
kubectl apply -f k8s/ingress.yaml
```

To access the app on Minikube via the `NodePort`:
```bash
minikube service killmypod-web
```
Or use the direct NodePort binding on `http://<minikube-ip>:30080`.

---

## 🛠️ Simulation Scenarios

- **Kill Backend**: Forces the Flask application to return `500 Internal Server Error` on almost all endpoints. It simulates a crashed service or bad release. Kubernetes Liveness Probe will notice and restart the pod.
- **Overload Server**: Simulates a sudden traffic spike by hogging the CPU loop for 15 seconds. High loads might cause slowness.
- **Break Database**: Severely interrupts the connection logic to the MySQL database. Simulates temporary DB cluster failure. Auto-heals in 20 seconds.

---

## 📊 Endpoints & Hooks
Good DevOps practice requires observability and health monitoring hooks:

- `/status`: Return current system health in JSON
- `/logs`: Retrieve recent logs
- `/healthz`: Liveness probe hook. Tells K8s if the app is terminally crashed.
- `/readyz`: Readiness probe hook. Tells K8s if dependencies (like Database) are ready.
- `/metrics`: Mock Prometheus-style metrics endpoint.

Enjoy breaking things. KillMyPod. 🪦
