# Data Model: Phase V - Cloud Deployment & Event-Driven Architecture

## Task Entity (Enhanced)
- id: UUID (primary key)
- userId: UUID (foreign key to user)
- title: String (task title)
- description: Text (optional description)
- status: Enum ['pending', 'in-progress', 'completed'] (default: 'pending')
- priority: Enum ['low', 'medium', 'high', 'critical'] (default: 'medium')
- tags: Array<String> (optional tags for categorization)
- dueDate: DateTime (optional due date)
- reminderTime: DateTime (when to send reminder)
- recurringPattern: Object (configuration for recurring tasks)
  - type: Enum ['daily', 'weekly', 'monthly', 'yearly']
  - interval: Integer (how often to repeat)
  - endDate: DateTime (when to stop recurring)
- createdAt: DateTime (timestamp)
- updatedAt: DateTime (timestamp)
- completedAt: DateTime (when task was completed)

## TaskEvent Entity
- id: UUID (primary key)
- taskId: UUID (foreign key to task)
- eventType: Enum ['created', 'updated', 'completed', 'deleted', 'recurring-triggered']
- eventData: JSON (detailed data about the change)
- timestamp: DateTime (when event occurred)
- userId: UUID (user who triggered the event)

## UserSession Entity
- id: UUID (primary key)
- userId: UUID (foreign key to user)
- websocketConnectionId: String (identifier for WebSocket connection)
- connectedAt: DateTime (when session started)
- lastActivity: DateTime (last interaction time)
- isActive: Boolean (whether session is currently active)

## AuditLog Entity
- id: UUID (primary key)
- userId: UUID (user who made change)
- taskId: UUID (task affected)
- action: String (what action was taken)
- oldValue: JSON (previous state)
- newValue: JSON (new state after change)
- timestamp: DateTime (when change occurred)
- ipAddress: String (IP of user making change)

## RecurringTaskTemplate Entity
- id: UUID (primary key)
- originalTaskId: UUID (reference to original task)
- pattern: Object (recurrence pattern)
  - type: Enum ['daily', 'weekly', 'monthly', 'yearly']
  - interval: Integer
  - daysOfWeek: Array<Integer> (for weekly patterns)
  - dayOfMonth: Integer (for monthly patterns)
- nextScheduledDate: DateTime (when next occurrence should be created)
- isActive: Boolean (whether recurrence should continue)
- maxOccurrences: Integer (optional maximum number of occurrences)
- createdAt: DateTime
- updatedAt: DateTime

## WebSocketMessage Entity
- id: UUID (primary key)
- userId: UUID (recipient)
- messageType: Enum ['task-created', 'task-updated', 'task-deleted', 'reminder-sent', 'sync-request']
- payload: JSON (message content)
- timestamp: DateTime
- isDelivered: Boolean (whether message was delivered)
- deliveryAttempts: Integer (number of delivery attempts)