---

description: "Task list for Phase V - Advanced Cloud Deployment"
---

# Tasks: Phase V - Advanced Cloud Deployment

**Input**: Design documents from `/specs/HEAD/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan in backend/src/, frontend/src/
- [X] T002 [P] Initialize Python project with FastAPI, SQLModel, Dapr SDK, Kafka Python client dependencies in backend/
- [X] T003 [P] Initialize TypeScript/React 18+/Next.js 14+ project in frontend/
- [X] T004 [P] Create /cloud folder for cloud manifests, Helm updates, CI/CD workflows, Dapr components
- [X] T005 [P] Set up Dapr integration for Pub/Sub, State, Jobs, Secrets, and Service Invocation in backend/src/dapr/
- [X] T006 [P] Set up Kafka integration for event-driven architecture in backend/src/kafka/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T007 Setup database schema and migrations framework with PostgreSQL/NeonDB in backend/src/database/
- [X] T008 [P] Implement authentication/authorization framework in backend/src/auth/
- [X] T009 [P] Setup API routing and middleware structure in backend/src/api/
- [X] T010 Create base models/entities that all stories depend on in backend/src/models/
- [X] T011 Configure error handling and logging infrastructure in backend/src/utils/
- [X] T012 Setup environment configuration management in backend/src/config/
- [X] T013 [P] Configure Dapr sidecar injection and components for Pub/Sub and State management in k8s/dapr-components/
- [X] T014 [P] Set up Kafka topics and consumer groups for event-driven architecture in k8s/kafka/
- [X] T015 [P] Implement Dapr-based job scheduling for recurring tasks and reminders in backend/src/services/job_scheduler.py
- [X] T016 [P] Configure Dapr secrets management for API keys and DB credentials in k8s/dapr-components/secrets.yaml

---

## Phase 3: User Story 1 - Advanced Task Management (Priority: P1) 🎯 MVP

**Goal**: Enable users to create recurring tasks that automatically generate new instances based on a schedule

**Independent Test**: Can be fully tested by creating a recurring task with a specific schedule and verifying that new task instances are created according to the schedule.

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T017 [P] [US1] Contract test for recurring task creation endpoint in tests/contract/test_recurring_tasks.py
- [X] T018 [P] [US1] Integration test for recurring task functionality in tests/integration/test_recurring_tasks.py

### Implementation for User Story 1

- [X] T019 [P] [US1] Create RecurringPattern model in backend/src/models/recurring_pattern.py
- [X] T020 [P] [US1] Update Task model with recurrence support in backend/src/models/task.py
- [X] T021 [US1] Implement RecurringTaskService in backend/src/services/recurring_task_service.py
- [X] T022 [US1] Implement RecurringPatternService in backend/src/services/recurring_pattern_service.py
- [X] T023 [US1] Implement recurring task creation endpoint in backend/src/api/v1/tasks.py
- [X] T024 [US1] Add recurring task functionality to frontend components in frontend/src/components/RecurringTaskForm.tsx
- [X] T025 [US1] Add validation and error handling for recurring tasks
- [X] T026 [US1] Add logging for recurring task operations

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Due Dates & Reminders (Priority: P2)

**Goal**: Allow users to set due dates for tasks and receive timely reminders

**Independent Test**: Can be fully tested by setting a due date for a task and verifying that a reminder is sent at the appropriate time.

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [X] T027 [P] [US2] Contract test for due date setting endpoint in tests/contract/test_due_dates.py
- [X] T028 [P] [US2] Contract test for reminder creation endpoint in tests/contract/test_reminders.py
- [X] T029 [P] [US2] Integration test for due date and reminder functionality in tests/integration/test_reminders.py

### Implementation for User Story 2

- [X] T030 [P] [US2] Create Reminder model in backend/src/models/reminder.py
- [X] T031 [US2] Update Task model to support due dates in backend/src/models/task.py
- [X] T032 [US2] Implement ReminderService in backend/src/services/reminder_service.py
- [X] T033 [US2] Implement due date setting endpoint in backend/src/api/v1/tasks.py
- [X] T034 [US2] Implement reminder creation endpoint in backend/src/api/v1/reminders.py
- [X] T035 [US2] Implement reminder scheduling logic in backend/src/services/reminder_scheduler.py
- [X] T036 [US2] Add due date and reminder functionality to frontend components in frontend/src/components/TaskDetail.tsx
- [X] T037 [US2] Integrate with User Story 1 components (if needed)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Task Priorities, Tags, and Search (Priority: P3)

**Goal**: Allow users to assign priorities and tags to tasks, and search/filter/sort their tasks

**Independent Test**: Can be fully tested by creating tasks with priorities and tags, then searching, filtering, and sorting them.

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [X] T038 [P] [US3] Contract test for priority setting endpoint in tests/contract/test_priorities.py
- [X] T039 [P] [US3] Contract test for tag assignment endpoint in tests/contract/test_tags.py
- [X] T040 [P] [US3] Contract test for search/filter/sort endpoint in tests/contract/test_search.py
- [X] T041 [P] [US3] Integration test for priority/tag/search functionality in tests/integration/test_task_management.py

### Implementation for User Story 3

- [X] T042 [P] [US3] Update Task model to support priorities and tags in backend/src/models/task.py
- [X] T043 [US3] Implement PriorityService in backend/src/services/priority_service.py
- [X] T044 [US3] Implement TagService in backend/src/services/tag_service.py
- [X] T045 [US3] Implement search/filter/sort functionality in backend/src/services/search_service.py
- [X] T046 [US3] Implement priority setting endpoint in backend/src/api/v1/tasks.py
- [X] T047 [US3] Implement tag assignment endpoint in backend/src/api/v1/tasks.py
- [X] T048 [US3] Implement search endpoint in backend/src/api/v1/tasks.py
- [X] T049 [US3] Add priority, tag, and search functionality to frontend components in frontend/src/components/TaskManagement.tsx

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Event Streaming & Dapr Integration

**Goal**: Integrate Kafka and Dapr for event-driven architecture

- [X] T050 [P] Implement Kafka producer for task events in backend/src/kafka/task_producer.py
- [X] T051 [P] Implement Kafka consumer for task events in backend/src/kafka/task_consumer.py
- [X] T052 Implement Dapr pub/sub for task notifications in backend/src/dapr/pubsub.py
- [X] T053 Implement Dapr state management for task caching in backend/src/dapr/state.py
- [X] T054 Implement Dapr service invocation for inter-service communication in backend/src/dapr/service_invocation.py
- [X] T055 Update recurring task service to publish events via Kafka in backend/src/services/recurring_task_service.py
- [X] T056 Update reminder service to publish events via Kafka in backend/src/services/reminder_service.py
- [X] T057 Update search service to consume events via Kafka in backend/src/services/search_service.py

---

## Phase 7: Cloud Deployment Preparation

**Goal**: Prepare for deployment to Oracle OKE

- [X] T058 Create Kubernetes manifests for backend in k8s/todo-app/backend.yaml
- [X] T059 Create Kubernetes manifests for frontend in k8s/todo-app/frontend.yaml
- [X] T060 Create Helm charts for cloud deployment in cloud/helm/
- [X] T061 Create Oracle OKE deployment configurations in cloud/oracle-oke/
- [X] T062 Create CI/CD pipeline with GitHub Actions in .github/workflows/deploy.yml
- [X] T063 Set up monitoring/logging with Prometheus+Grafana in cloud/monitoring/

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T064 [P] Documentation updates in docs/
- [X] T065 Code cleanup and refactoring
- [X] T066 Performance optimization across all stories
- [X] T067 [P] Additional unit tests (if requested) in backend/tests/unit/ and frontend/tests/unit/
- [X] T068 Security hardening
- [X] T069 Run quickstart.md validation
- [X] T070 [P] Create CI/CD pipeline with GitHub Actions for automated build + deploy
- [X] T071 [P] Set up monitoring/logging with Prometheus+Grafana or cloud-native tools
- [X] T072 [P] Prepare cloud deployment manifests for Oracle OKE (primary) or alternatives
- [X] T073 [P] Test deployment on local Minikube before cloud deployment
- [X] T074 [P] Verify backward compatibility with existing Phase III/IV functionality

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Event Streaming & Dapr Integration (Phase 6)**: Depends on User Stories 1-3 completion
- **Cloud Deployment Preparation (Phase 7)**: Can run in parallel with Phase 6
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Contract test for recurring task creation endpoint in tests/contract/test_recurring_tasks.py"
Task: "Integration test for recurring task functionality in tests/integration/test_recurring_tasks.py"

# Launch all models for User Story 1 together:
Task: "Create RecurringPattern model in backend/src/models/recurring_pattern.py"
Task: "Update Task model with recurrence support in backend/src/models/task.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence