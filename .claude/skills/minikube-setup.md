# Minikube Cluster Setup & Management

## Purpose
Local Kubernetes cluster (Minikube) ko install, start, configure aur troubleshoot karna taake zero-cost deployment ho sake.

## Scope
- Minikube installation
- Cluster start/stop
- Addons & driver setup

## Responsibilities / Key Capabilities
1. OS-specific Minikube install commands generate karo (Windows: choco, Mac: brew)
2. Minikube start with --driver=docker aur sufficient resources (--memory=4096 --cpus=2)
3. Addons enable karo (ingress, metrics-server)
4. Cluster health check commands do (kubectl get nodes, pods -A)
5. Common errors troubleshoot karo (driver issues, port conflicts)
6. Minikube IP aur service URLs provide karo
7. Cleanup commands do (minikube stop/delete)