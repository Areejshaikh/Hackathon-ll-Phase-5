# Docker Containerization for Todo Chatbot App

This document provides instructions for building and running the Todo Chatbot application using Docker containers.

## Prerequisites

- Docker Engine installed (version 20.10 or higher)
- Docker Compose (if using compose file)

## Build Instructions

### Individual Services

#### Frontend (Next.js)
```bash
# Navigate to frontend directory
cd frontend

# Build the Docker image
docker build -t todo-frontend:latest .

# Run the container
docker run -p 3000:3000 todo-frontend:latest
```

#### Backend (FastAPI)
```bash
# Navigate to backend directory
cd backend

# Build the Docker image
docker build -t todo-backend:latest .

# Run the container with environment variables
docker run -p 8000:8000 --env-file .env todo-backend:latest
```

### Using Docker Compose (Recommended)

Build and run both services together:

```bash
# Build and start services
docker-compose up --build

# Or run in detached mode
docker-compose up --build -d
```

## Environment Variables

Both services require environment variables to run properly:

### Backend Environment Variables
The backend service requires the following environment variables, typically stored in `backend/.env`:
- `DATABASE_URL`: Database connection string
- `BETTER_AUTH_SECRET`: Secret key for authentication
- `COHERE_API_KEY`: API key for Cohere integration

### Frontend Environment Variables
The frontend expects API endpoints to be configured properly to connect to the backend.

## Ports

- Frontend (Next.js): Port 3000
- Backend (FastAPI): Port 8000

## Docker Images

- `todo-frontend:latest` - Next.js frontend application
- `todo-backend:latest` - FastAPI backend application

## Health Checks

After starting the containers, verify they are running properly:

- Frontend: Visit http://localhost:3000
- Backend: Visit http://localhost:8000/docs (Swagger UI)

## Troubleshooting

### Common Issues

1. **Port already in use**
   - Ensure ports 3000 and 8000 are available
   - Use `netstat -an | grep :3000` or `lsof -i :3000` to check

2. **Environment variables not loaded**
   - Verify `.env` file exists in the backend directory
   - Check that environment variables are properly set

3. **Build context too large**
   - Ensure `.dockerignore` files are properly configured
   - Large build context can slow down builds significantly

### Useful Commands

```bash
# View running containers
docker ps

# View container logs
docker logs todo-frontend
docker logs todo-backend

# Stop containers
docker-compose down

# Clean up all containers, networks, and images
docker system prune -a
```

## Production Considerations

- Use specific image tags instead of `latest` in production
- Implement proper secrets management
- Configure resource limits and health checks
- Set up monitoring and logging