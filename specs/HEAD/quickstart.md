# Quickstart Guide: Phase V - Advanced Cloud Deployment

## Overview
This guide provides instructions for setting up and running the Todo Pro application with Phase V features (Advanced Cloud Deployment with event-driven architecture using Kafka and Dapr).

## Prerequisites

- Node.js v18+ (for frontend)
- Python 3.11+ (for backend)
- PostgreSQL (for primary database)
- Docker Desktop
- Minikube (for local Kubernetes)
- kubectl
- Dapr CLI
- Java 11+ (for Kafka)

## Local Development Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd todo-pro
```

### 2. Install Dapr
```bash
# Download and install Dapr CLI
# Follow instructions at https://docs.dapr.io/getting-started/install-dapr-cli/

# Initialize Dapr
dapr init
```

### 3. Start Kafka Locally with Strimzi
```bash
# Create a namespace for Kafka
kubectl create namespace kafka

# Deploy Strimzi operator
kubectl apply -f https://strimzi.io/examples/latest/examples/install/cluster-operator -n kafka

# Deploy Kafka cluster
kubectl apply -f https://strimzi.io/examples/latest/examples/kafka/kafka-ephemeral-single.yaml -n kafka

# Wait for Kafka to be ready
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s -n kafka
```

### 4. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your database connection details and other configurations

# Run database migrations
python -m alembic upgrade head

# Start the backend with Dapr
dapr run --app-id todo-backend --app-port 8000 --dapr-http-port 3500 -- python -m uvicorn src.main:app --reload
```

### 5. Frontend Setup
```bash
# Open a new terminal and navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env
# Edit .env with your backend API URL and other configurations

# Start the development server
npm run dev
```

## Cloud Deployment Setup (Oracle OKE)

### 1. Prepare Cloud Environment
```bash
# Install Oracle Cloud CLI (OCI CLI)
# Follow instructions at https://docs.oracle.com/en-us/iaas/Content/API/SDKDocs/cliinstall.htm

# Login to Oracle Cloud
oci setup config

# Create OKE cluster
oci ce cluster create --name todo-cluster --vcn-id <vcn-id> --subnet-ids <subnet-id-1>,<subnet-id-2>
```

### 2. Configure kubectl for OKE
```bash
# Get cluster credentials
oci ce cluster create-kubeconfig --cluster-id <cluster-id> --file $HOME/.kube/config

# Verify connection
kubectl get nodes
```

### 3. Deploy Dapr to OKE
```bash
# Install Dapr to the cluster
dapr init --kubernetes

# Verify Dapr is running
dapr status -k
```

### 4. Deploy Kafka to OKE
```bash
# Create namespace for Kafka
kubectl create namespace kafka

# Deploy Strimzi operator
kubectl apply -f https://strimzi.io/examples/latest/examples/install/cluster-operator -n kafka

# Deploy Kafka cluster
kubectl apply -f https://strimzi.io/examples/latest/examples/kafka/kafka-ephemeral-single.yaml -n kafka

# Wait for Kafka to be ready
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s -n kafka
```

### 5. Deploy Application to OKE
```bash
# Create necessary namespaces
kubectl create namespace todo-app

# Deploy application components
kubectl apply -f cloud/oracle-oke/todo-backend.yaml -n todo-app
kubectl apply -f cloud/oracle-oke/todo-frontend.yaml -n todo-app

# Verify deployment
kubectl get pods -n todo-app
```

## Using Advanced Features

### Creating Recurring Tasks
1. Navigate to the task creation page
2. Fill in the task details
3. Click on "Set Recurrence" option
4. Select recurrence pattern (daily, weekly, monthly, etc.)
5. Save the task

### Setting Due Dates and Reminders
1. Create or edit a task
2. Set the due date and time
3. Optionally set a reminder time (e.g., 1 hour before due)
4. Save the task

### Using Priorities and Tags
1. When creating or editing a task, select a priority level (low, medium, high, urgent)
2. Add tags by typing and pressing Enter after each tag
3. Save the task

### Searching, Filtering, and Sorting
1. Use the search bar to find tasks by title, description, or tags
2. Apply filters using the filter panel (by status, priority, due date, etc.)
3. Sort tasks using the sort dropdown (by due date, priority, creation date, etc.)

## Monitoring and Logging

### Local Monitoring
```bash
# Start Prometheus and Grafana locally
docker-compose -f monitoring/local/docker-compose.yml up -d

# Access Grafana at http://localhost:3000
# Access Prometheus at http://localhost:9090
```

### Cloud Monitoring
1. Access Oracle Cloud Console
2. Navigate to Monitoring service
3. View metrics and logs for your OKE cluster

## Troubleshooting

### Common Issues

#### Dapr Sidecar Not Starting
- Ensure Dapr is initialized: `dapr init`
- Check Dapr status: `dapr status -k` (for Kubernetes)

#### Kafka Connection Issues
- Verify Kafka cluster is running: `kubectl get kafka -n kafka`
- Check Kafka logs: `kubectl logs -l strimzi.io/name=my-cluster-kafka -n kafka`

#### Database Connection Issues
- Verify PostgreSQL is accessible
- Check environment variables in `.env` file

#### Frontend Cannot Connect to Backend
- Ensure backend is running with Dapr: `dapr run --app-id ...`
- Check CORS settings in backend configuration
- Verify API endpoints in frontend environment variables

### Useful Commands

```bash
# Check Dapr sidecars
dapr status -k

# View application logs
kubectl logs -l app=todo-backend -n todo-app

# Check Kafka topics
kubectl exec -it my-cluster-kafka-0 -n kafka -- bin/kafka-topics.sh --bootstrap-server localhost:9092 --list

# Send test event to Kafka via Dapr
curl -X POST http://localhost:3500/v1.0/bindings/kafka-topic \
  -H "Content-Type: application/json" \
  -d '{
    "data": {"message": "Test message"},
    "operation": "create"
  }'
```

## Next Steps

1. Explore the API documentation at `/docs` endpoint
2. Review the Dapr components configuration in `k8s/dapr-components/`
3. Customize Kafka topics and consumers in `k8s/kafka/`
4. Set up CI/CD pipeline using GitHub Actions in `.github/workflows/`