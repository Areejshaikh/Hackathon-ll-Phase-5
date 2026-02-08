# Data Model: Phase V - Advanced Cloud Deployment

## Overview
This document defines the data models for the Phase V Advanced Cloud Deployment, including entities, relationships, and validation rules.

## Core Entities

### User
Represents a registered user in the system.

**Fields:**
- `id` (UUID): Unique identifier for the user
- `email` (String): User's email address (unique, validated)
- `username` (String): User's chosen username (unique, 3-30 chars)
- `password_hash` (String): Hashed password (using bcrypt or similar)
- `created_at` (DateTime): Timestamp when user was created
- `updated_at` (DateTime): Timestamp when user was last updated
- `preferences` (JSON): User preferences including timezone, notification settings

**Validation:**
- Email must be valid email format
- Username must be alphanumeric with underscores/hyphens, 3-30 chars
- Password must meet strength requirements (handled during registration)

### Task
Represents a user task with properties like title, description, status, priority, tags, due date, recurrence pattern.

**Fields:**
- `id` (UUID): Unique identifier for the task
- `user_id` (UUID): Foreign key linking to the owning user
- `title` (String): Task title (required, max 200 chars)
- `description` (Text): Detailed task description (optional)
- `status` (Enum): Task status (to-do, in-progress, completed, archived)
- `priority` (Enum): Task priority (low, medium, high, urgent)
- `due_date` (DateTime): Date/time when task is due (optional)
- `created_at` (DateTime): Timestamp when task was created
- `updated_at` (DateTime): Timestamp when task was last updated
- `completed_at` (DateTime): Timestamp when task was completed (optional)
- `tags` (Array<String>): Array of tags associated with the task
- `recurrence_pattern` (JSON): Recurrence pattern if this is a recurring task

**Validation:**
- Title is required and must be 1-200 characters
- Status must be one of the allowed enum values
- Priority must be one of the allowed enum values
- Due date must be in the future if provided
- Tags must be alphanumeric with hyphens/underscores, max 50 tags, max 30 chars each

**Relationships:**
- Belongs to one User
- Has many Reminders (one-to-many)

### RecurringPattern
Defines how often a task recurs (daily, weekly, monthly, etc.).

**Fields:**
- `id` (UUID): Unique identifier for the pattern
- `task_id` (UUID): Foreign key linking to the parent task
- `pattern_type` (Enum): Type of recurrence (daily, weekly, monthly, yearly, custom)
- `interval` (Integer): Interval multiplier (e.g., every 2 weeks)
- `days_of_week` (Array<Integer>): Days of week for weekly patterns (0=Sunday, 6=Saturday)
- `day_of_month` (Integer): Day of month for monthly patterns (1-31)
- `occurrences` (Integer): Number of times to repeat (null for indefinite)
- `end_date` (DateTime): Date when recurrence should end (optional)
- `created_at` (DateTime): Timestamp when pattern was created
- `updated_at` (DateTime): Timestamp when pattern was last updated

**Validation:**
- Pattern type must be one of the allowed enum values
- Interval must be positive integer
- Days of week must be integers between 0-6
- Day of month must be between 1-31
- Occurrences must be positive integer if provided
- End date must be in the future if provided

**Relationships:**
- Belongs to one Task
- Generates many Task instances (one-to-many)

### Reminder
Represents a scheduled notification for a task due date.

**Fields:**
- `id` (UUID): Unique identifier for the reminder
- `task_id` (UUID): Foreign key linking to the associated task
- `user_id` (UUID): Foreign key linking to the user who owns the task
- `scheduled_time` (DateTime): Time when the reminder should be sent
- `sent_time` (DateTime): Time when the reminder was actually sent (optional)
- `method` (Enum): Method of delivery (email, push_notification, sms)
- `status` (Enum): Status of the reminder (scheduled, sent, failed)
- `created_at` (DateTime): Timestamp when reminder was created
- `updated_at` (DateTime): Timestamp when reminder was last updated

**Validation:**
- Scheduled time must be in the future
- Method must be one of the allowed enum values
- Status must be one of the allowed enum values

**Relationships:**
- Belongs to one Task
- Belongs to one User

## State Transitions

### Task Status Transitions
- `to-do` → `in-progress`: When user starts working on task
- `in-progress` → `to-do`: When user returns task to pending state
- `in-progress` → `completed`: When user finishes the task
- `completed` → `in-progress`: When user reopens completed task
- Any status → `archived`: When user archives the task

### Reminder Status Transitions
- `scheduled` → `sent`: When reminder is successfully delivered
- `scheduled` → `failed`: When reminder delivery fails
- `failed` → `scheduled`: When retrying a failed reminder

## Indexes

### Task Table
- Index on `user_id` for efficient user task retrieval
- Index on `status` for filtering by status
- Index on `due_date` for sorting and filtering by due date
- Composite index on `(user_id, status)` for common queries

### Reminder Table
- Index on `user_id` for efficient user reminder retrieval
- Index on `scheduled_time` for scheduling queries
- Index on `status` for filtering by status
- Composite index on `(user_id, status)` for common queries

## Constraints

### Task Constraints
- Prevent creation of tasks with due dates in the past
- Limit number of tags per task to 50
- Prevent deletion of completed tasks within 30 days (soft delete)

### RecurringPattern Constraints
- Prevent infinite recurrence patterns without end conditions
- Validate that recurrence patterns are logically consistent

### Reminder Constraints
- Prevent creation of reminders for tasks that are already completed
- Ensure only one active reminder per task per delivery method