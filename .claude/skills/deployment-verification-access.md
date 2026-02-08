# Deployment Verification & Access

## Purpose
Deployment successful hone ke baad verify karna aur app access karna (Minikube IP se).

## Scope
- Pod/service check
- Port-forward
- Ingress (optional)

## Responsibilities / Key Capabilities
1. kubectl get pods, svc, ingress check karo
2. minikube service <service-name> --url se frontend/backend access karo
3. Port-forward for testing (kubectl port-forward svc/todo-frontend 3000:3000)
4. Logs check karo (kubectl logs -f <pod>)
5. Chatbot test karo (icon click → chat open → Cohere response)
6. Common issues troubleshoot karo (ImagePullBackOff, CrashLoopBackOff)
7. Cleanup commands do (helm uninstall, minikube delete)