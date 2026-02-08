# Docker Containerization & Gordon Usage

## Purpose
Frontend (Next.js) aur backend (FastAPI) ko production-ready Docker images mein containerize karna aur Docker AI Agent (Gordon) use kar ke smart Docker operations perform karna.

## Scope
- Dockerfiles creation
- Multi-stage builds
- Gordon AI assistance (fallback to CLI)

## Responsibilities / Key Capabilities
1. Production-optimized Dockerfiles banao (frontend: node builder + runtime, backend: python slim)
2. .dockerignore add karo (unnecessary files ignore karo)
3. Gordon commands generate karo (e.g., "docker ai build production image for FastAPI")
4. Agar Gordon unavailable ho to standard docker build commands do
5. Images tag karo (todo-frontend:latest, todo-backend:latest)
6. Local test commands do (docker run -p 3000:3000 todo-frontend)
7. Security best practices follow karo (non-root user, no secrets in image)