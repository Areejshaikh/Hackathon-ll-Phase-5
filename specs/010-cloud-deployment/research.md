# Research Document: Phase V - Cloud Deployment & Event-Driven Architecture

## Decision: Dapr Kafka Component Configuration
**Rationale**: Dapr provides native Kafka pub/sub component that abstracts direct Kafka client usage. This enables consistent pub/sub patterns across different messaging systems.
**Alternatives considered**: Direct Kafka client integration, RabbitMQ, Apache Pulsar
**Chosen approach**: Dapr Kafka component with Strimzi for local, Redpanda for cloud

## Decision: Production Kubernetes Resource Requirements
**Rationale**: Based on typical resource usage for Python/Next.js applications with Dapr sidecars, initial estimates provide sufficient overhead for production workloads.
**Alternatives considered**: Minimal resources (risk of performance issues), Over-provisioned resources (cost inefficiency)
**Chosen approach**: 512Mi memory / 250m CPU per service container, 256Mi memory / 125m CPU per Dapr sidecar

## Decision: Dapr Sidecar Injection in Helm Charts
**Rationale**: Dapr provides annotation-based sidecar injection that works seamlessly with existing Kubernetes deployments without requiring major architecture changes.
**Alternatives considered**: Manual sidecar containers, Init containers for Dapr setup
**Chosen approach**: Dapr annotations on Kubernetes deployments for automatic sidecar injection

## Decision: Oracle OKE Cluster Setup Parameters
**Rationale**: Oracle's always-free tier provides sufficient resources for development and small-scale production while ensuring cost-effectiveness.
**Alternatives considered**: Paid tiers with higher resource allocation, Alternative clouds (AKS, GKE)
**Chosen approach**: Oracle OKE with always-free tier (2 OCPU, 24GB RAM) for production, Minikube for local development

## Decision: Dapr Jobs API Implementation Patterns
**Rationale**: Dapr Jobs API provides a platform-agnostic way to schedule tasks that integrates well with the existing architecture and ensures portability.
**Alternatives considered**: CronJobs, external schedulers, application-level scheduling
**Chosen approach**: Dapr Jobs API for reminder scheduling and recurring task creation

## Decision: Real-time Communication Method
**Rationale**: WebSocket connections provide low-latency bidirectional communication suitable for real-time task synchronization requirements.
**Alternatives considered**: Server-Sent Events (SSE), Polling, Long polling
**Chosen approach**: WebSocket service with Dapr state management for session tracking

## Decision: Kafka Provider Selection
**Rationale**: For local development, Strimzi provides robust Kafka operator that runs well on Minikube. For cloud deployment, Redpanda offers serverless option with free tier suitable for the requirements.
**Alternatives considered**: Confluent Cloud, AWS MSK, Self-hosted on Oracle
**Chosen approach**: Strimzi on Minikube, Redpanda Cloud serverless free tier on Oracle OKE

## Decision: Monitoring Solution
**Rationale**: Prometheus and Grafana provide comprehensive observability stack that works well with Kubernetes and Dapr, with good community support.
**Alternatives considered**: Cloud-native monitoring, ELK stack, Datadog
**Chosen approach**: Prometheus + Grafana for local, with option to integrate Oracle Monitoring in production

## Decision: CI/CD Platform
**Rationale**: GitHub Actions provides seamless integration with GitHub repositories and supports the required automation for Docker builds and Helm deployments.
**Alternatives considered**: Jenkins, GitLab CI, CircleCI
**Chosen approach**: GitHub Actions with OCI-compatible container registry for Docker images