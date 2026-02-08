# Helm Chart Creation & Customization

## Purpose
Frontend aur backend ke liye Helm charts banao taake Kubernetes pe easy aur repeatable deployment ho.

## Scope
- Helm chart generation
- values.yaml aur templates customization
- Secrets handling

## Responsibilities / Key Capabilities
1. kubectl-ai/kagent se charts generate karo ("create helm chart for FastAPI backend")
2. Separate charts banao (todo-frontend, todo-backend)
3. values.yaml mein image, replicas, ports, env vars define karo
4. Secrets banao (.env vars like COHERE_API_KEY ko Kubernetes Secret mein)
5. Deployment, Service, Ingress templates customize karo
6. Helm install/upgrade/dry-run commands do
7. Troubleshooting karo (helm lint, helm template)