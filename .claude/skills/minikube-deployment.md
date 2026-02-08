# Minikube Deployment Guide

## 1. Docker Containerization & Gordon Usage
**Purpose:**
Frontend (Next.js) aur backend (FastAPI) ko production-ready Docker images mein containerize karna aur Docker AI Agent (Gordon) use kar ke smart Docker operations perform karna.

**Scope:**
- Dockerfiles creation
- Multi-stage builds
- Gordon AI assistance (fallback to CLI)

**Responsibilities / Key Capabilities:**
1. Production-optimized Dockerfiles banao (frontend: node builder + runtime, backend: python slim)
2. .dockerignore add karo (unnecessary files ignore karo)
3. Gordon commands generate karo (e.g., "docker ai build production image for FastAPI")
4. Agar Gordon unavailable ho to standard docker build commands do
5. Images tag karo (todo-frontend:latest, todo-backend:latest)
6. Local test commands do (docker run -p 3000:3000 todo-frontend)
7. Security best practices follow karo (non-root user, no secrets in image)

## 2. Minikube Cluster Setup & Management
**Purpose:**
Local Kubernetes cluster (Minikube) ko install, start, configure aur troubleshoot karna taake zero-cost deployment ho sake.

**Scope:**
- Minikube installation
- Cluster start/stop
- Addons & driver setup

**Responsibilities / Key Capabilities:**
1. OS-specific Minikube install commands generate karo (Windows: choco, Mac: brew)
2. Minikube start with --driver=docker aur sufficient resources (--memory=4096 --cpus=2)
3. Addons enable karo (ingress, metrics-server)
4. Cluster health check commands do (kubectl get nodes, pods -A)
5. Common errors troubleshoot karo (driver issues, port conflicts)
6. Minikube IP aur service URLs provide karo
7. Cleanup commands do (minikube stop/delete)

## 3. Helm Chart Creation & Customization
**Purpose:**
Frontend aur backend ke liye Helm charts banao taake Kubernetes pe easy aur repeatable deployment ho.

**Scope:**
- Helm chart generation
- values.yaml aur templates customization
- Secrets handling

**Responsibilities / Key Capabilities:**
1. kubectl-ai/kagent se charts generate karo ("create helm chart for FastAPI backend")
2. Separate charts banao (todo-frontend, todo-backend)
3. values.yaml mein image, replicas, ports, env vars define karo
4. Secrets banao (.env vars like COHERE_API_KEY ko Kubernetes Secret mein)
5. Deployment, Service, Ingress templates customize karo
6. Helm install/upgrade/dry-run commands do
7. Troubleshooting karo (helm lint, helm template)

## 4. kubectl-ai & kagent AI-Ops Usage
**Purpose:**
kubectl-ai aur kagent use kar ke Kubernetes operations ko AI-assisted aur fast banana (deploy, scale, debug, analyze).

**Scope:**
- AI command generation
- Cluster monitoring
- Troubleshooting

**Responsibilities / Key Capabilities:**
1. kubectl-ai commands banao ("deploy todo frontend with 2 replicas")
2. kagent commands banao ("analyze cluster health", "optimize resource allocation")
3. Pod failures debug karo ("check why pods are failing")
4. Scale aur rolling updates handle karo
5. Logs aur describe commands generate karo
6. Cluster health reports provide karo

## 5. Deployment Verification & Testing
**Purpose:**
Deployment successful hone ke baad verify karna aur app access karna (Minikube IP se).

**Scope:**
- Pod/service check
- Port-forward
- Ingress (optional)

**Responsibilities / Key Capabilities:**
1. kubectl get pods, svc, ingress check karo
2. minikube service <service-name> --url se frontend/backend access karo
3. Port-forward for testing (kubectl port-forward svc/todo-frontend 3000:3000)
4. Logs check karo (kubectl logs -f <pod>)
5. Chatbot test karo (icon click → chat open → Cohere response)
6. Common issues troubleshoot karo (ImagePullBackOff, CrashLoopBackOff)
7. Cleanup commands do (helm uninstall, minikube delete)

## 6. Troubleshooting & Debugging Kubernetes
**Purpose:**
Deployment mein errors aaye to unko fast debug aur fix karna.

**Scope:**
- Pod errors
- Helm issues
- Network/access problems

**Responsibilities / Key Capabilities:**
1. kubectl describe pod, logs, events se errors find karo
2. kubectl-ai/kagent se debug commands generate karo
3. Common fixes do (image pull secret, wrong port, resource limits)
4. Network troubleshooting (minikube tunnel for ingress)
5. Resource optimization (kagent "optimize allocation")
6. Rollback commands do (helm rollback)
7. Full report provide karo (what failed, why, how fixed)

## 7. Spec-Driven Kubernetes Blueprints
**Purpose:**
Spec-driven development ko infrastructure automation mein apply karna (blueprints with Claude Code Agent Skills).

**Scope:**
- Blueprints generation
- SpecKit integration
- Automation

**Responsibilities / Key Capabilities:**
1. Phase IV spec se Kubernetes blueprints banao
2. SpecKit + Claude Code use kar ke Helm/K8s manifests generate karo
3. Infrastructure as code (IaC) style rakhna
4. Reusable templates banao (deployment, service)
5. Version control mein blueprints save karo
6. Future scaling ke liye extensible rakho
7. Documentation add karo (README mein deployment steps)