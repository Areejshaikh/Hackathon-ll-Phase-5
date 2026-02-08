HEAD
# Multi-stage Dockerfile for Next.js frontend
# Builder stage: Install dependencies and build the application

# Use Node 18 as base image

FROM node:18-alpine AS builder

# Set working directory
WORKDIR /app


# Copy package files
COPY package.json package-lock.json ./

# Install dependencies
RUN npm ci --only=production

# Copy source code
COPY . .

# Build the Next.js application
RUN npm run build

# Runtime stage: Serve the built application
FROM node:18-alpine AS runtime

# Install dumb-init to handle signals properly
RUN apk add --no-cache dumb-init

# Install git (needed for some dependencies that might be pulled from git)
RUN apk add --no-cache git

# Copy package files
COPY package*.json ./

# Install all dependencies (including dev dependencies for building)
RUN npm ci

# Copy the rest of the application code
COPY . .

# Build the application
RUN npm run build

# Production stage
FROM node:18-alpine
>>>>>>> 182b153 (phase-4)

# Set working directory
WORKDIR /app

HEAD
# Copy package files
COPY package.json package-lock.json ./

# Install dumb-init for proper signal handling
RUN apk add --no-cache dumb-init

# Copy package files
COPY package*.json ./


# Install only production dependencies
RUN npm ci --only=production && npm cache clean --force

HEAD
# Copy the built application from the builder stage
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/node_modules ./node_modules

# Expose port 3000
EXPOSE 3000

# Add user with limited permissions
RUN addgroup -g 1001 -S nodejs && \
    adduser -S nextjs -u 1001
USER nextjs

# Start the application with dumb-init
ENTRYPOINT ["dumb-init"]
=======
# Copy built application from builder stage
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/node_modules ./node_modules

# Expose port
EXPOSE 3000

# Health check - ping a simple route
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD wget -qO- http://localhost:3000/health || exit 1

# Start the application with dumb-init
ENTRYPOINT ["dumb-init", "--"]
>>>>>>> 182b153 (phase-4)
CMD ["npm", "start"]