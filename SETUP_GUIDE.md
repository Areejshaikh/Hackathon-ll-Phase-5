# Todo Pro - Complete Setup Guide

## Overview
Todo Pro is a comprehensive task management application featuring advanced capabilities like recurring tasks, due dates & reminders, priorities/tags, search/filter/sort functionality, and real-time synchronization. The application is built with event-driven architecture using Kafka and Dapr, and is designed for deployment on Oracle OKE.

## Architecture Components

### Backend (Python/FastAPI)
- **Core Services**: Task management, user authentication, recurring tasks, reminders
- **Event-Driven Architecture**: Kafka for messaging, Dapr for pub/sub and state management
- **Real-Time Sync**: WebSocket service for live updates across devices
- **Notifications**: Email, push, and SMS notifications via notification service
- **Audit Trail**: Comprehensive logging of all user actions

### Frontend (React/Next.js)
- **Task Management**: Full CRUD operations with advanced filtering and sorting
- **Real-Time Updates**: WebSocket integration for live synchronization
- **Responsive UI**: Works across all device sizes

### Infrastructure
- **Containerization**: Docker for packaging applications
- **Orchestration**: Kubernetes with Dapr sidecars
- **Event Streaming**: Apache Kafka for asynchronous communication
- **Monitoring**: Prometheus and Grafana for observability
- **Deployment**: Oracle Kubernetes Engine (OKE)

## Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker and Docker Compose
- Kubernetes cluster (Minikube recommended for local development)
- Dapr runtime installed

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   # Copy the example environment file
   cp .env.example .env
   # Update the values in .env as needed
   ```

4. Run database migrations:
   ```bash
   python -m alembic upgrade head
   ```

5. Start the backend:
   ```bash
   uvicorn src.main:app --reload --port 8000
   ```

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   # Copy the example environment file
   cp .env.example .env.local
   # Update NEXT_PUBLIC_API_URL to point to your backend
   ```

4. Start the development server:
   ```bash
   npm run dev
   ```

### Dapr Setup
1. Initialize Dapr:
   ```bash
   dapr init
   ```

2. Run the application with Dapr:
   ```bash
   dapr run --app-id todo-backend --app-port 8000 -- python -m uvicorn src.main:app --reload
   ```

## Event-Driven Architecture

### Kafka Integration
The application uses Kafka for asynchronous communication between services:
- Task events (create, update, delete)
- Reminder events
- Audit trail events

### Dapr Components
- **Pub/Sub**: For event-driven communication
- **State Management**: For caching and session storage
- **Secrets**: For secure credential management
- **Service Invocation**: For reliable inter-service communication

## Real-Time Synchronization

The application features real-time synchronization across all connected devices using:
- WebSocket connections per user session
- Event broadcasting when tasks are created/updated/deleted
- Automatic UI updates without page refresh

## Deployment to Oracle OKE

### Prerequisites
- Oracle Cloud account with OKE cluster provisioned
- OCI CLI configured
- Docker images pushed to a registry accessible from OKE

### Deployment Steps
1. Update the Kubernetes manifests in `cloud/oracle-oke/` with your specific configurations
2. Apply the manifests to your OKE cluster:
   ```bash
   kubectl apply -f cloud/oracle-oke/
   ```
3. Verify the deployment:
   ```bash
   kubectl get pods -n todo-app
   ```

### CI/CD Pipeline
The repository includes a GitHub Actions workflow in `.github/workflows/deploy.yml` that:
- Runs tests on pull requests
- Builds Docker images on merge to main
- Deploys to Oracle OKE automatically

## Monitoring and Observability

### Logging
- Structured logging with log levels
- Centralized log aggregation in Kubernetes
- Application performance monitoring

### Metrics
- Prometheus for metric collection
- Grafana for visualization
- Predefined dashboards in `cloud/monitoring/dashboard.json`

## Security Features

### Authentication & Authorization
- JWT-based authentication
- Role-based access control
- Secure session management

### Data Protection
- Encrypted communication (HTTPS/WSS)
- Secure credential storage with Dapr secrets
- Input validation and sanitization

## Troubleshooting

### Common Issues
1. **Dapr Sidecar Not Starting**: Ensure Dapr runtime is installed and initialized
2. **Kafka Connection Issues**: Verify Kafka broker is running and accessible
3. **WebSocket Connection Failures**: Check CORS settings and proxy configuration

### Useful Commands
- Check application logs: `kubectl logs -f deployment/todo-backend -n todo-app`
- Port forward to services: `kubectl port-forward svc/todo-backend-service -n todo-app 8000:80`
- Check Dapr sidecar status: `kubectl get pods -n todo-app -o yaml | grep dapr`

## Scaling Recommendations

### Horizontal Pod Autoscaling
Configure HPA for automatic scaling based on CPU/memory usage:
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: todo-backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: todo-backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

### Database Scaling
Consider using a managed database service with read replicas for improved performance and availability.

## Conclusion

This setup provides a robust, scalable, and feature-rich task management application with real-time capabilities. The event-driven architecture ensures loose coupling between services, while the Dapr integration simplifies distributed system challenges.