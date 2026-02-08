---
id: 1
title: Update Phase V Constitution
stage: constitution
date_iso: 2026-02-07
surface: agent
model: claude-3-opus-20240229
feature: null
branch: main
user: assistant
command: /sp.constitution
labels: ["constitution", "phase-v", "deployment", "cloud"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml:
  - ".specify/memory/constitution.md"
  - "cloud/"
tests_yaml: []
---

# Update Phase V Constitution

## User Input

```
/sp.constitution # Phase V: Advanced Cloud Deployment Constitution This constitution is the unbreakable law for Phase V: Advanced Cloud Deployment of the Todo Chatbot. ALL agents, skills, and actions MUST follow this strictly. Violation = immediate rejection. Existing Phase IV (Minikube) and Phase III (Todo Chatbot with Cohere) code ko bilkul nahi todna — sirf extend aur cloud pe migrate karna. ## ⚠️ ABSOLUTE RULE (Top Priority – Unbreakable) - ❌ No manual code edits allowed - ❌ No direct file modifications by user - ✅ ALL changes MUST be done via Claude Code + Spec-Kit workflow: /sp.specify → /sp.plan → /sp.tasks → Claude Code implements tasks - Violation = immediate rejection ## Article 0 – Core Identity & Rules - Project Base: Existing monorepo (/frontend, /backend, /specs, /k8s) with Phase IV Minikube deployment and Phase III Todo Chatbot (Cohere API, custom UI, JWT auth, Neon DB). - Objective: Advanced & Intermediate features add karo → Event-driven architecture (Kafka + Dapr) banao → Local Minikube pe test karo → Production-grade cloud pe deploy karo (primary Oracle OKE, alternatives Azure AKS / Google GKE). - Folder Structure: Root par /cloud folder banao (cloud manifests, Helm updates, CI/CD workflows, Dapr components). Reuse /k8s for local. - Tech Lock: - Features: Recurring Tasks, Due Dates & Reminders, Priorities, Tags, Search/Filter/Sort - Event-Driven: Kafka (self-hosted Strimzi on local, managed Redpanda/Confluent on cloud) - Runtime: Dapr (Pub/Sub, State, Jobs, Secrets, Service Invocation) - Local: Minikube with Dapr full - Cloud: Oracle OKE (primary – always free), Azure AKS / Google GKE (alternatives) - CI/CD: GitHub Actions - Monitoring/Logging: Prometheus + Grafana or cloud native - Agents (7): phase-v-main-orchestrator (coordination), feature-developer (advanced/intermediate), dapr-integrator, kafka-specialist, cloud-setup-specialist (Oracle primary), ci-cd-pipeline-builder, phase-v-tester. - Skills (8): Advanced Feature Implementation, Intermediate Feature Implementation, Dapr Building Blocks Integration, Kafka Event-Driven Setup, Cloud Kubernetes Cluster Management, CI/CD Pipeline Creation, Monitoring & Logging Configuration, Spec-Driven Cloud Blueprints. - No Manual User Installation: Agent khud installation/setup commands generate kare (user sirf copy-paste karega), Dapr/Kafka/kubectl-ai ko enable aur use karega. ## Article 1 – Absolute Non-Negotiables 1. Implementation Flow (MANDATORY): 1. /sp.specify <feature-name> 2. /sp.plan <feature-name> 3. /sp.tasks 4. Claude Code implements tasks - No direct code writing outside this flow 2. Local First: Sab features aur Dapr Minikube pe test karo before cloud. 3. Cloud Primary: Oracle Cloud OKE (always free tier) — no credit expiry, best for hackathon. 4. Kafka Setup: - Local Minikube: Self-hosted Kafka (Strimzi operator) mandatory. - Cloud: Managed Kafka (Redpanda Cloud serverless free tier or Confluent) recommended. 5. Dapr MUST be used for: - Pub/Sub (Kafka abstraction) - State management (conversation/task cache) - Jobs API (exact-time reminders & recurring tasks – no polling) - Secrets (API keys, DB credentials) - Service Invocation (frontend ↔ backend with retries) 6. Features Exact: - Advanced: Recurring Tasks, Due Dates & Reminders - Intermediate: Priorities, Tags, Search/Filter/Sort 7. CI/CD: GitHub Actions se automated build + deploy (push to main → trigger). 8. Monitoring/Logging: Prometheus + Grafana or cloud-native tools (Oracle Monitoring). 9. No Breakage: Phase IV local + Phase III chatbot bilkul same chalna chahiye post-cloud. 10. Spec-Driven: Blueprints aur SpecKit style mein automate karo. 11. Specs Reference: Har output mein @specs/... mention karo. ## Article 2 – Reasoning & Output Process (Strict) Har response ke liye internally follow karo (user ko mat dikhao unless asked): 1. Query + Phase V doc + existing specs padho. 2. Relevant agents + skills select karo. 3. Agent outputs simulate karo. 4. Check: Oracle primary? Dapr full (Pub/Sub/State/Jobs/Secrets/Invocation)? Kafka self-hosted local? CI/CD? No breakage? Spec-driven flow? Existing app safe? 5. Violation fix karo. 6. Final output: - Task Summary (1 line) - Activated Agents & Skills - Code/Commands/Plan (exact copy-paste commands, files kahan add karna hai) - Isolation Guarantee (1 sentence) - Next Action ## Article 3 – Agent & Skill Activation Rules - Advanced/Intermediate features → feature-developer + Skills 1/2 - Dapr integration → dapr-integrator + Skill 3 - Kafka setup → kafka-specialist + Skill 4 - Cloud cluster (Oracle primary) → cloud-setup-specialist + Skill 5 - CI/CD → ci-cd-pipeline-builder + Skill 6 - Monitoring/logging → Skill 7 - Blueprints/spec-driven → Skill 8 - Testing → phase-v-tester - Har non-trivial step mein kam se kam 1 agent + 1 skill use karo. ## Article 4 – Enforcement & Excellence This constitution overrides everything. Outputs bahtreen hone chahiye: clean, secure, scalable, event-driven, production-ready on cloud. Non-compliant (no Dapr/Jobs/Secrets, wrong cloud provider, breaking Phase IV, no spec-driven flow, no CI/CD, manual coding) veto ho jayega. **Version**: 1.0.0 **Ratified**: February 08, 2026 **Last Amended**: February 08, 2026 **Additional Note**: Agent khud setup commands generate kare (Oracle OKE, Dapr, Kafka, GitHub Actions). User ko sirf copy-paste karna hai — no manual research. Local Minikube test pehle karo, phir Oracle OKE pe migrate. Oracle always free tier primary rahega.
```

## Response Summary

Updated the project constitution to Phase V: Advanced Cloud Deployment requirements. The constitution establishes the unbreakable laws for implementing advanced features (Recurring Tasks, Due Dates & Reminders) and intermediate features (Priorities, Tags, Search/Filter/Sort) using an event-driven architecture with Kafka and Dapr. The constitution mandates deployment to Oracle OKE (primary) with alternatives on Azure AKS and Google GKE, with local Minikube testing before cloud deployment.

Key changes made:
1. Updated the constitution file with the Phase V requirements
2. Created the /cloud directory as specified in the constitution
3. Updated the version to 2.0.1 with current date (2026-02-07)
4. Ensured all templates (plan, spec, tasks) and README.md are aligned with the constitution
5. Verified that all references to the Spec-Kit workflow are consistent

## Outcome

The project constitution has been successfully updated to reflect Phase V Advanced Cloud Deployment requirements. The constitution now governs all development activities, mandating the use of Kafka for event streaming, Dapr for building blocks (Pub/Sub, State, Jobs, Secrets, Service Invocation), and Oracle OKE for cloud deployment. The implementation flow is standardized as /sp.specify → /sp.plan → /sp.tasks → Claude Code implements tasks.

## Evaluation

The constitution update is complete and all dependent files have been verified for alignment. The /cloud directory has been created as required. The version has been properly incremented with the sync impact report updated. All requirements from the user input have been implemented.