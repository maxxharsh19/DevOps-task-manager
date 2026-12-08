# DevOps Task Manager

[![DevSecOps CI](https://github.com/maxxharsh19/DevOps-task-manager/actions/workflows/devsecops-ci.yml/badge.svg?branch=feature/taskflow-devsecops)](https://github.com/maxxharsh19/DevOps-task-manager/actions/workflows/devsecops-ci.yml)

A containerized task management application demonstrating a practical DevOps and DevSecOps workflow using Docker, GitHub Actions, Kubernetes, Helm, Argo CD and container security tools.

**Repository:** https://github.com/maxxharsh19/DevOps-task-manager

---

## Project Overview

DevOps Task Manager is a web-based task management application with a Python Flask backend and an HTML, CSS and JavaScript frontend.

The project demonstrates application containerization, automated security scanning, Kubernetes deployment, Helm-based configuration management and GitOps using Argo CD.

The current Kubernetes environment is a local single-node Kind cluster.

## Architecture

```mermaid
flowchart TD
    Developer --> GitHub
    GitHub --> CI[GitHub Actions CI]

    CI --> Helm[Helm Validation]
    CI --> Gitleaks[Gitleaks]
    CI --> Bandit[Bandit]
    CI --> Audit[pip-audit]
    CI --> Docker[Docker Build]
    CI --> Trivy[Trivy Scanning]

    GitHub --> ArgoCD[Argo CD]
    ArgoCD --> HelmChart[Helm Chart]
    HelmChart --> K8s[Kind Kubernetes Cluster]

    K8s --> FrontendService[Frontend NodePort Service]
    FrontendService --> Frontend[Frontend Nginx]
    Frontend --> BackendService[Backend ClusterIP Service]
    BackendService --> Backend[Flask API with Gunicorn]
    Backend --> PVC[Persistent Volume Claim]
    PVC --> Data[JSON Task Storage]

    HPA[Horizontal Pod Autoscaler] --> FrontendDeployment[Frontend Deployment]
```

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript, Nginx |
| Backend | Python 3.12, Flask, Gunicorn |
| Storage | JSON file, Kubernetes PVC |
| Containers | Docker, Docker Compose |
| CI | GitHub Actions |
| Security | Gitleaks, Bandit, pip-audit, Trivy |
| Testing | pytest |
| Orchestration | Kubernetes, Kind |
| Packaging | Helm |
| GitOps | Argo CD |
| Autoscaling | HPA, Metrics Server |
| Monitoring | Prometheus, Grafana |
| Version Control | Git, GitHub |
| OS | Linux |

## Implemented Features

### 1. Docker and Containerization
- Separate frontend and backend Docker images.
- Docker Compose for local application execution.
- Nginx reverse proxy for backend API requests.
- Non-root container execution.

### 2. GitHub Actions DevSecOps Pipeline

The CI workflow performs:

- Automated backend API tests using pytest (10 test cases).
- Helm chart linting and manifest rendering.
- Gitleaks secret scanning.
- Bandit Python static security analysis.
- pip-audit dependency vulnerability scanning.
- Docker Compose image builds.
- Trivy vulnerability scans for backend and frontend images.

Trivy is configured to fail the pipeline on detected HIGH and CRITICAL vulnerabilities, while ignoring unfixed findings.

### 3. Kubernetes Deployment
- Backend and frontend Deployments.
- Backend ClusterIP Service.
- Frontend NodePort Service.
- Readiness and liveness probes.
- CPU and memory requests and limits.
- Persistent Volume Claim for task data.

### 4. Helm
- Kubernetes resources managed through Helm templates.
- Configurable images, replicas, probes and resources.
- HPA configuration through Helm values.
- Existing PVC referenced by the chart rather than managed by Helm.

### 5. GitOps with Argo CD
- Argo CD monitors the GitHub feature branch.
- Helm chart is used as the application source.
- Automated synchronization and self-healing enabled.
- Frontend replica count is ignored by Argo CD so HPA can manage scaling.

### 6. Horizontal Pod Autoscaling
- CPU-based frontend autoscaling.
- Minimum replicas: 2.
- Maximum replicas: 3.
- Target CPU utilization: 60%.
- Scale-up and scale-down behavior tested under generated load.

### 7. Container Security
- Backend runs as UID 10001.
- Frontend runs as UID 101.
- Non-root execution enforced for application containers.
- Privilege escalation disabled.
- All Linux capabilities dropped from application containers.
- RuntimeDefault seccomp profile configured.
- Backend initialization container receives limited CHOWN capability for persistent storage ownership.

### 8. Monitoring with Prometheus and Grafana

- Prometheus deployed in a dedicated Kubernetes monitoring namespace.
- kube-state-metrics and node-exporter provide Kubernetes and node metrics.
- Grafana configured with Prometheus as its default data source.
- TaskFlow dashboard created with CPU, memory and Kubernetes health panels.
- Helm configuration maintained in the `monitoring/` directory.
- Prometheus data retention configured for 24 hours.

## Persistent Storage

Task data is stored in a JSON file mounted through a Kubernetes Persistent Volume Claim.

| Setting | Value |
|---|---|
| PVC | taskflow-data |
| Capacity | 1 GiB |
| Access mode | ReadWriteOnce |
| Environment | Local Kind cluster |

**Note:** The project currently uses JSON file storage, not PostgreSQL or another external database.

## Validation and Testing

The following have been verified in the local environment:

- GitHub Actions DevSecOps workflow completed successfully, including API tests and security/build checks.
- All 10 backend API tests passed locally using pytest.
- Helm lint and template rendering passed.
- Argo CD reported Synced and Healthy.
- Backend and frontend Kubernetes pods reached Running state.
- Backend container identity verified as UID 10001.
- Frontend container identity verified as UID 101.
- Application API returned HTTP 200.
- Three existing tasks remained available after deployment.
- PVC remained Bound.
- HPA scaled the frontend from 2 to 3 replicas under load and back to 2 after load removal.
- Grafana successfully queried the Prometheus data source and the TaskFlow dashboard was saved.

## Run Locally with Docker Compose

### Prerequisites

- Git
- Docker
- Docker Compose

### Clone the repository

```bash
git clone --branch feature/taskflow-devsecops --single-branch https://github.com/maxxharsh19/DevOps-task-manager.git
cd DevOps-task-manager
```

### Start the application

```bash
docker compose up --build -d
```

Open the application:

http://localhost:18080

Test the API:

```bash
curl http://localhost:18080/api/tasks
```

Stop the application:

```bash
docker compose down
```

## Repository Structure

```text
DevOps-task-manager/
├── .github/
│   └── workflows/
│       └── devsecops-ci.yml
├── backend/
│   ├── app/
│   ├── tests/
│   │   └── test_routes.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html
│   ├── app.js
│   └── style.css
├── helm/
│   └── taskflow/
│       ├── Chart.yaml
│       ├── values.yaml
│       └── templates/
├── k8s/
├── kind/
├── argocd/
├── monitoring/
│   ├── prometheus-values.yaml
│   └── grafana-values.yaml
├── docker-compose.yml
└── README.md
```

## Current Environment and Limitations

- Kubernetes deployment is demonstrated on a local single-node Kind cluster, not a production cloud cluster.
- Container images are loaded into Kind locally; remote registry publishing is not currently implemented.
- JSON file storage is used instead of a managed database.
- HPA is configured for the frontend.
- Prometheus and Grafana are configured for the local Kind cluster. Monitoring data uses non-persistent storage.
- Local cluster security configuration may differ from production environments.

## Future Improvements

- Expand API test coverage for additional edge cases.
- Add monitoring alert rules and notification integration.
- Add deployment screenshots and evidence.
- Explore remote container registry integration.

## Author

**Harsh Raj**

DevOps / DevSecOps Enthusiast

GitHub: https://github.com/maxxharsh19
