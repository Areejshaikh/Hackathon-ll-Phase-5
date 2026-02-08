# Quickstart Guide: Phase V - Cloud Deployment & Event-Driven Architecture

## Prerequisites
- Docker Desktop with Kubernetes enabled OR Minikube
- Dapr CLI installed
- Kubectl installed
- Node.js 18+ and Python 3.11+
- GitHub account for CI/CD

## Local Setup (Minikube)

### 1. Install and Start Minikube
```bash
minikube start --driver=docker --cpus=4 --memory=8g
minikube addons enable ingress
```

### 2. Install Dapr on Minikube
```bash
dapr init -k
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=dapr-operator --namespace=dapr-system
```

### 3. Install Kafka using Strimzi Operator
```bash
kubectl create namespace kafka
kubectl apply -f 'https://strimzi.io/install/latest?namespace=kafka' -n kafka
kubectl wait --for=condition=ready pod -l name=strimzi-cluster-operator --namespace=kafka
```

### 4. Create Kafka Cluster and Topics
```bash
# Apply Kafka cluster configuration
cat <<EOF | kubectl apply -f -
apiVersion: kafka.strimzi.io/v1beta2
kind: Kafka
metadata:
  name: my-cluster
  namespace: kafka
spec:
  kafka:
    version: 3.6.0
    replicas: 1
    listeners:
      - name: plain
        port: 9092
        type: internal
        tls: false
      - name: tls
        port: 9093
        type: internal
        tls: true
    config:
      offsets.topic.replication.factor: 1
      transaction.state.log.replication.factor: 1
      transaction.state.log.min.isr: 1
      default.replication.factor: 1
      min.insync.replicas: 1
      inter.broker.protocol.version: "3.6"
    storage:
      type: jbod
      volumes:
      - id: 0
        type: persistent-claim
        size: 10Gi
        deleteClaim: false
  zookeeper:
    replicas: 1
    storage:
      type: persistent-claim
      size: 5Gi
      deleteClaim: false
  entityOperator:
    topicOperator: {}
    userOperator: {}
EOF

# Create Kafka topics
cat <<EOF | kubectl apply -f -
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaTopic
metadata:
  name: task-events
  labels:
    strimzi.io/cluster: my-cluster
  namespace: kafka
spec:
  partitions: 3
  replicas: 1
  config:
    retention.ms: 7200000
    segment.bytes: 1073741824
---
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaTopic
metadata:
  name: reminders
  labels:
    strimzi.io/cluster: my-cluster
  namespace: kafka
spec:
  partitions: 3
  replicas: 1
  config:
    retention.ms: 7200000
    segment.bytes: 1073741824
---
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaTopic
metadata:
  name: task-updates
  labels:
    strimzi.io/cluster: my-cluster
  namespace: kafka
spec:
  partitions: 3
  replicas: 1
  config:
    retention.ms: 7200000
    segment.bytes: 1073741824
EOF
```

### 5. Configure Dapr Components
```bash
# Create Dapr components directory
mkdir -p ./dapr-components

# Create Kafka pubsub component
cat <<EOF > ./dapr-components/pubsub.yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "my-cluster-kafka-bootstrap:9092"
  - name: consumerGroup
    value: "dapr-group"
  - name: clientID
    value: "dapr-client"
  - name: authRequired
    value: "false"
EOF

# Create state store component
cat <<EOF > ./dapr-components/statestore.yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
spec:
  type: state.redis
  version: v1
  metadata:
  - name: redisHost
    value: "localhost:6379"
  - name: redisPassword
    value: ""
  - name: actorStateStore
    value: "true"
EOF

# Create secret store component
cat <<EOF > ./dapr-components/secretstore.yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: local-secret-store
spec:
  type: secretstores.local.file
  version: v1
  metadata:
  - name: secretsFile
    value: "/var/run/secrets/dapr/local-secrets.json"
  - name: nestedSeparator
    value: ":"
EOF

# Apply components
kubectl apply -f ./dapr-components/
```

### 6. Deploy Application Services
```bash
# Build and deploy the application with Dapr sidecars
kubectl apply -f k8s/todo-app/
kubectl wait --for=condition=ready pod -l app=todo-backend
kubectl wait --for=condition=ready pod -l app=todo-frontend
```

### 7. Verify Local Setup
```bash
# Check all pods are running
kubectl get pods

# Check Dapr sidecars are injected
kubectl get pods -o yaml | grep dapr.io/enabled

# Access the application
minikube service todo-frontend --url
```

## Cloud Deployment (Oracle OKE)

### 1. Create Oracle Cloud Account
- Sign up for Oracle Cloud Free Tier (always free services)
- Install Oracle Cloud CLI (oci)

### 2. Create OKE Cluster
```bash
# Create a new compartment (optional)
oci iam compartment create --compartment-id <tenancy-id> --name todo-app --description "Todo Application"

# Create the OKE cluster
oci ce cluster create --name todo-cluster \
  --kubernetes-version v1.26.2 \
  --vcn-id <vcn-id> \
  --service-lb-subnet-ids <subnet-id-1>,<subnet-id-2> \
  --compartment-id <compartment-id>
```

### 3. Connect to OKE Cluster
```bash
# Get cluster kubeconfig
oci ce cluster create-kubeconfig --cluster-id <cluster-id> --file ~/.kube/config --region us-sanjose-1

# Verify connection
kubectl cluster-info
```

### 4. Install Dapr on OKE
```bash
dapr init -k --runtime-version=1.10.0
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=dapr-operator --namespace=dapr-system
```

### 5. Connect to Managed Kafka (Redpanda Cloud)
```bash
# Get connection details from Redpanda Cloud
# Create secret for Kafka connection
kubectl create secret generic kafka-config \
  --from-literal=brokers=<redpanda-brokers> \
  --from-literal=username=<username> \
  --from-literal=password=<password>
```

### 6. Deploy Application to OKE
```bash
# Apply the same deployment configurations used in local setup
kubectl apply -f k8s/todo-app/
kubectl wait --for=condition=ready pod -l app=todo-backend
kubectl wait --for=condition=ready pod -l app=todo-frontend
```

### 7. Set Up Load Balancer and Ingress
```bash
# Create public load balancer service or ingress
kubectl apply -f k8s/ingress.yaml
```

## CI/CD Pipeline Setup

### 1. Configure GitHub Secrets
In your GitHub repository settings, add these secrets:
- `OCI_TENANCY_ID`: Your Oracle Cloud tenancy ID
- `OCI_USER_ID`: Your Oracle Cloud user ID
- `OCI_REGION`: Your Oracle Cloud region (e.g., us-sanjose-1)
- `OCI_FINGERPRINT`: Your Oracle Cloud key fingerprint
- `OCI_PRIVATE_KEY_CONTENT`: Your Oracle Cloud private key content
- `DOCKERHUB_USERNAME`: Docker Hub username
- `DOCKERHUB_TOKEN`: Docker Hub access token

### 2. Enable GitHub Actions
GitHub Actions workflow file will be created at `.github/workflows/deploy.yml` during task implementation.

### 3. Deploy Process
- Push code to main branch to trigger deployment
- GitHub Actions will build Docker images and deploy to Oracle OKE
- Automated testing will run before production deployment

## Verification Steps

### Local Verification
1. Create a task in the UI
2. Verify event is published to Kafka (check topic messages)
3. Verify WebSocket message is sent for real-time sync
4. Set a reminder and verify it triggers at the correct time
5. Create a recurring task and verify new instances are created automatically

### Cloud Verification
1. Access application via public URL
2. Perform the same verification steps as local
3. Check monitoring dashboards
4. Verify auto-scaling behavior under load

## Troubleshooting

### Dapr Issues
```bash
# Check Dapr logs
dapr logs -k

# Restart Dapr sidecars
kubectl delete pod <pod-name> --grace-period=0
```

### Kafka Issues
```bash
# Check Kafka status
kubectl get kafka -n kafka

# Check topic details
kubectl describe kafkatopic <topic-name> -n kafka
```

### Oracle Cloud Issues
```bash
# Verify cluster status
oci ce cluster cluster-detail --cluster-id <cluster-id>

# Check node pools
oci ce nodepool list --compartment-id <compartment-id>
```