"""
API routing and middleware structure for Todo Pro backend
"""

from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Callable
import time
import logging

# Initialize logger
logger = logging.getLogger(__name__)

# Create FastAPI app instance
app = FastAPI(title="Todo Pro API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Add request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next: Callable):
    start_time = time.time()
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.2f}s")
    
    return response


# Add rate limiting middleware (basic implementation)
REQUEST_LIMIT = 100  # requests per minute
REQUEST_WINDOW = 60  # seconds
client_requests = {}


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next: Callable):
    client_ip = request.client.host
    
    # Initialize client entry if not exists
    if client_ip not in client_requests:
        client_requests[client_ip] = []
    
    # Clean old requests outside the window
    current_time = time.time()
    client_requests[client_ip] = [
        req_time for req_time in client_requests[client_ip] 
        if current_time - req_time < REQUEST_WINDOW
    ]
    
    # Check if limit exceeded
    if len(client_requests[client_ip]) >= REQUEST_LIMIT:
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "Rate limit exceeded"}
        )
    
    # Add current request timestamp
    client_requests[client_ip].append(current_time)
    
    response = await call_next(request)
    return response


# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": time.time()}


# Include WebSocket routes
from . import websocket
app.include_router(websocket.router)

# Error handlers
@app.exception_handler(404)
async def not_found_error(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=404,
        content={"detail": "Resource not found"}
    )


@app.exception_handler(500)
async def internal_error(request: Request, exc: HTTPException):
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )