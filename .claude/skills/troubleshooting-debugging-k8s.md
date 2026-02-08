# Troubleshooting & Debugging Kubernetes

## Purpose
Deployment mein errors aaye to unko fast debug aur fix karna.

## Scope
- Pod errors
- Helm issues
- Network/access problems

## Responsibilities / Key Capabilities
1. kubectl describe pod, logs, events se errors find karo
2. kubectl-ai/kagent se debug commands generate karo
3. Common fixes do (image pull secret, wrong port, resource limits)
4. Network troubleshooting (minikube tunnel for ingress)
5. Resource optimization (kagent "optimize allocation")
6. Rollback commands do (helm rollback)
7. Full report provide karo (what failed, why, how fixed)