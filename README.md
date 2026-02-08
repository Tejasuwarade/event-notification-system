# Event Notification System

A scalable, asynchronous event processing system built with Django REST Framework that handles event notifications (EMAIL, SMS, PUSH) with callback support and graceful shutdown capabilities.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [High-Level Design (HLD)](#high-level-design-hld)
- [Low-Level Design (LLD)](#low-level-design-lld)
- [Architecture Diagrams](#architecture-diagrams)
  - [Sequence Diagram](#sequence-diagram)
  - [Class Diagram](#class-diagram)
  - [Use Case Diagram](#use-case-diagram)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Setup and Installation](#setup-and-installation)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Deployment](#deployment)

## Overview

The Event Notification System is designed to handle asynchronous event processing for different notification types (EMAIL, SMS, PUSH). The system accepts events via REST API, processes them asynchronously using worker threads, and sends callbacks to registered URLs upon completion.

### Key Characteristics

- **Asynchronous Processing**: Events are queued and processed by dedicated worker threads
- **Type-Specific Queues**: Separate queues for EMAIL, SMS, and PUSH notifications
- **Graceful Shutdown**: System handles shutdown signals gracefully, completing in-flight events
- **Callback Support**: Automatic HTTP callbacks to registered URLs after processing
- **Error Handling**: Comprehensive error handling with status tracking
- **FIFO Guarantee**: Events are processed in First-In-First-Out order

## Features

- ✅ RESTful API for event submission
- ✅ Asynchronous event processing with worker threads
- ✅ Type-specific processing queues (EMAIL, SMS, PUSH)
- ✅ Configurable processing times per event type
- ✅ HTTP callback notifications
- ✅ Graceful shutdown handling
- ✅ Health check endpoint
- ✅ Comprehensive error handling
- ✅ PostgreSQL database support
- ✅ Docker containerization
- ✅ Unit test coverage

## High-Level Design (HLD)

### System Architecture

The system follows a **Producer-Consumer** pattern with the following components:

```
┌─────────────┐
│   Client    │
│  (External) │
└──────┬──────┘
       │ HTTP POST
       ▼
┌─────────────────────────────────────┐
│         API Layer                    │
│  ┌───────────────────────────────┐  │
│  │   EventCreateView              │  │
│  │   - Validates input            │  │
│  │   - Creates Event record       │  │
│  │   - Enqueues event ID          │  │
│  └───────────────────────────────┘  │
└──────────────┬───────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│      Queue Layer                     │
│  ┌──────────┐  ┌──────────┐        │
│  │ EMAIL    │  │   SMS    │  PUSH  │
│  │  Queue   │  │  Queue   │  Queue │
│  └────┬─────┘  └────┬─────┘        │
└───────┼─────────────┼───────────────┘
        │             │
        ▼             ▼
┌─────────────────────────────────────┐
│    Worker Threads                    │
│  ┌──────────┐  ┌──────────┐        │
│  │ Email    │  │   SMS    │  PUSH  │
│  │ Worker   │  │  Worker  │ Worker │
│  └────┬─────┘  └────┬─────┘        │
└───────┼─────────────┼───────────────┘
        │             │
        ▼             ▼
┌─────────────────────────────────────┐
│    Processing Layer                  │
│  - Simulates processing time         │
│  - Updates event status              │
│  - Handles errors                    │
└──────────────┬───────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│    Callback Layer                    │
│  - Sends HTTP POST to callback URL  │
│  - Includes event status & metadata  │
└─────────────────────────────────────┘
```

### Component Responsibilities

1. **API Layer**: Handles HTTP requests, validates input, creates events, and enqueues them
2. **Queue Layer**: Manages separate queues for each event type (EMAIL, SMS, PUSH)
3. **Worker Layer**: Dedicated threads that consume events from queues
4. **Processing Layer**: Simulates event processing with configurable delays
5. **Callback Layer**: Sends HTTP callbacks to registered URLs
6. **Database Layer**: PostgreSQL for event persistence

### Data Flow

1. Client sends POST request to `/api/events` with event details
2. API validates input and creates Event record in database
3. Event ID is enqueued to appropriate queue (EMAIL/SMS/PUSH)
4. API immediately returns 202 Accepted response
5. Worker thread picks up event from queue
6. Worker processes event (simulates processing time)
7. Event status is updated (COMPLETED/FAILED)
8. HTTP callback is sent to registered callback URL
9. Client receives callback notification

## Low-Level Design (LLD)

### Module Structure

#### 1. **API Module** (`api/`)

- **`views.py`**: 
  - `EventCreateView`: Handles POST requests for event creation
  - `HealthView`: Health check endpoint
  - Checks shutdown flag before accepting new events

- **`serializers.py`**:
  - `EventCreateSerializer`: Validates event creation input
  - Validates eventType, payload, and callbackUrl

- **`urls.py`**: URL routing configuration

#### 2. **Core Module** (`core/`)

- **`models.py`**:
  - `Event`: Django model representing an event
    - Fields: id (UUID), event_type, payload, callback_url, status, error_message, created_at, processed_at
    - Status transitions: PENDING → COMPLETED/FAILED

- **`enums.py`**:
  - `EventType`: EMAIL, SMS, PUSH
  - `EventStatus`: PENDING, COMPLETED, FAILED

- **`queues.py`**:
  - Three separate `queue.Queue()` instances for EMAIL, SMS, PUSH
  - `get_queue_for_event_type()`: Returns appropriate queue

- **`processors.py`**:
  - `process_event()`: Core processing logic
    - Fetches event from database
    - Simulates processing time (EMAIL: 5s, SMS: 3s, PUSH: 2s)
    - Handles random failures (10% probability)
    - Updates event status and processed_at timestamp
    - Triggers callback
  - `worker()`: Worker thread function
    - Continuously polls queue until shutdown
    - Processes events in FIFO order
  - `start_workers()`: Initializes three worker threads
  - `shutdown_event`: Threading.Event for graceful shutdown

- **`callbacks.py`**:
  - `send_callback()`: Sends HTTP POST to callback URL
    - Constructs payload with event details
    - Handles timeout and errors gracefully

- **`shutdown.py`**:
  - `register_shutdown_signals()`: Registers SIGINT/SIGTERM handlers
  - Sets shutdown_event flag on signal reception

- **`apps.py`**:
  - `CoreConfig`: Django app configuration
  - Starts workers after migrations complete

### Database Schema

```sql
Event
├── id (UUID, Primary Key)
├── event_type (VARCHAR) - EMAIL, SMS, or PUSH
├── payload (JSON)
├── callback_url (URL)
├── status (VARCHAR) - PENDING, COMPLETED, FAILED
├── error_message (TEXT, nullable)
├── created_at (TIMESTAMP)
└── processed_at (TIMESTAMP, nullable)
```

### Threading Model

- **3 Worker Threads**: One per event type (EMAIL, SMS, PUSH)
- **Daemon Threads**: Automatically terminate when main process exits
- **Graceful Shutdown**: Workers complete in-flight events before stopping
- **Queue-based Communication**: Thread-safe queue operations

### Error Handling

- **Event Not Found**: Worker skips processing if event doesn't exist
- **Processing Failures**: 10% random failure simulation, status set to FAILED
- **Callback Failures**: Silently handled (logged in production)
- **Shutdown**: New events rejected with 503 status during shutdown

## Architecture Diagrams

### Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API as EventCreateView
    participant DB as PostgreSQL
    participant Queue as Event Queue
    participant Worker as Worker Thread
    participant Callback as Callback Service

    Client->>API: POST /api/events<br/>{eventType, payload, callbackUrl}
    
    alt System is shutting down
        API-->>Client: 503 Service Unavailable
    else System is operational
        API->>API: Validate input
        API->>DB: Create Event record
        DB-->>API: Event created (id, status=PENDING)
        API->>Queue: Enqueue event.id
        API-->>Client: 202 Accepted<br/>{eventId, message}
        
        Note over Queue,Worker: Asynchronous Processing
        
        Queue->>Worker: Dequeue event.id
        Worker->>DB: Fetch Event by id
        DB-->>Worker: Event object
        
        Worker->>Worker: Simulate processing<br/>(sleep based on type)
        
        alt Processing succeeds
            Worker->>DB: Update status=COMPLETED
        else Processing fails
            Worker->>DB: Update status=FAILED<br/>error_message
        end
        
        Worker->>DB: Update processed_at timestamp
        Worker->>Callback: send_callback(event)
        Callback->>Client: HTTP POST callback_url<br/>{eventId, eventType, status, processedAt}
    end
```

### Class Diagram

```mermaid
classDiagram
    class EventCreateView {
        +post(request) Response
        -check_shutdown() bool
        -create_event() Event
        -enqueue_event() void
    }
    
    class EventCreateSerializer {
        +eventType: ChoiceField
        +payload: JSONField
        +callbackUrl: URLField
        +validate_payload() dict
    }
    
    class Event {
        +id: UUID
        +event_type: CharField
        +payload: JSONField
        +callback_url: URLField
        +status: CharField
        +error_message: TextField
        +created_at: DateTimeField
        +processed_at: DateTimeField
        +save() void
    }
    
    class EventType {
        <<enumeration>>
        EMAIL
        SMS
        PUSH
    }
    
    class EventStatus {
        <<enumeration>>
        PENDING
        COMPLETED
        FAILED
    }
    
    class QueueManager {
        +EMAIL_QUEUE: Queue
        +SMS_QUEUE: Queue
        +PUSH_QUEUE: Queue
        +get_queue_for_event_type(event_type) Queue
    }
    
    class EventProcessor {
        +process_event(event_id, event_type) void
        +worker(queue, event_type) void
        +start_workers() void
        -shutdown_event: ThreadEvent
    }
    
    class CallbackService {
        +send_callback(event) void
        -build_payload(event) dict
    }
    
    class ShutdownHandler {
        +register_shutdown_signals() void
        +handle_shutdown(signum, frame) void
    }
    
    EventCreateView --> EventCreateSerializer : uses
    EventCreateView --> Event : creates
    EventCreateView --> QueueManager : uses
    Event --> EventType : uses
    Event --> EventStatus : uses
    EventProcessor --> Event : processes
    EventProcessor --> QueueManager : consumes from
    EventProcessor --> CallbackService : triggers
    CallbackService --> Event : reads from
    ShutdownHandler --> EventProcessor : controls
```

### Use Case Diagram

```mermaid
graph TB
    subgraph "External Actors"
        Client[Client Application]
        CallbackReceiver[Callback Receiver]
    end
    
    subgraph "Event Notification System"
        API[API Layer]
        Queue[Queue System]
        Worker[Worker Threads]
        DB[(Database)]
        Callback[Callback Service]
    end
    
    Client -->|1. Submit Event| API
    API -->|2. Store Event| DB
    API -->|3. Enqueue Event| Queue
    API -->|4. Return 202 Accepted| Client
    
    Queue -->|5. Dequeue Event| Worker
    Worker -->|6. Fetch Event| DB
    Worker -->|7. Process Event| Worker
    Worker -->|8. Update Status| DB
    Worker -->|9. Trigger Callback| Callback
    Callback -->|10. Send Notification| CallbackReceiver
    
    style Client fill:#e1f5ff
    style CallbackReceiver fill:#e1f5ff
    style API fill:#fff4e1
    style Queue fill:#fff4e1
    style Worker fill:#fff4e1
    style DB fill:#e8f5e9
    style Callback fill:#fff4e1
```

## Technology Stack

- **Framework**: Django 5.0.1
- **API**: Django REST Framework 3.15.1
- **Database**: PostgreSQL 15
- **Language**: Python 3.11
- **HTTP Client**: requests 2.31.0
- **WSGI Server**: Gunicorn 21.2.0
- **Containerization**: Docker & Docker Compose
- **Testing**: pytest 8.0.0, pytest-django 4.8.0

## Project Structure

```
event-notification-system/
├── api/                    # API application
│   ├── tests/             # API tests
│   │   ├── test_event_creation.py
│   │   ├── test_event_validation.py
│   │   ├── test_event_processing.py
│   │   ├── test_event_shutdown.py
│   │   └── test_callback.py
│   ├── views.py           # API views
│   ├── serializers.py     # Request serializers
│   └── urls.py            # URL routing
├── core/                   # Core application
│   ├── tests/             # Core tests
│   ├── models.py          # Event model
│   ├── enums.py           # EventType, EventStatus
│   ├── queues.py          # Queue management
│   ├── processors.py      # Event processing logic
│   ├── callbacks.py       # Callback service
│   ├── shutdown.py        # Graceful shutdown
│   └── apps.py            # App configuration
├── app/                    # Django project settings
│   ├── settings.py        # Django settings
│   ├── urls.py            # Root URL config
│   └── wsgi.py            # WSGI application
├── manage.py              # Django management script
├── requirements.txt       # Python dependencies
├── Dockerfile             # Docker image definition
├── docker-compose.yml     # Docker Compose configuration
├── pytest.ini             # Pytest configuration
└── README.md              # This file
```

## Setup and Installation

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd event-notification-system
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file:
   ```env
   POSTGRES_DB=event_notification_db
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=your_password
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Start development server**
   ```bash
   python manage.py runserver
   ```

   The API will be available at `http://localhost:8000`

### Docker Setup

1. **Create `.env` file** (same as above)

2. **Build and start containers**
   ```bash
   docker-compose up --build
   ```

   The API will be available at `http://localhost:8080`

3. **Stop containers**
   ```bash
   docker-compose down
   ```

## API Documentation

### Base URL

- Local: `http://localhost:8000/api`
- Docker: `http://localhost:8080/api`

### Endpoints

#### 1. Health Check

**GET** `/api/health/`

Check if the API is running.

**Response:**
```json
{
  "status": "ok"
}
```

**Status Code:** `200 OK`

---

#### 2. Create Event

**POST** `/api/events`

Submit a new event for processing.

**Request Body:**
```json
{
  "eventType": "EMAIL",
  "payload": {
    "to": "user@example.com",
    "subject": "Welcome",
    "body": "Welcome to our service!"
  },
  "callbackUrl": "https://your-app.com/callbacks"
}
```

**Request Parameters:**
- `eventType` (required): One of `EMAIL`, `SMS`, or `PUSH`
- `payload` (required): JSON object containing event-specific data
- `callbackUrl` (required): Valid URL where callback will be sent

**Success Response:**
```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Event accepted for processing"
}
```

**Status Code:** `202 Accepted`

**Error Responses:**

- `400 Bad Request`: Invalid input data
  ```json
  {
    "eventType": ["This field is required."],
    "payload": ["Payload cannot be empty"]
  }
  ```

- `503 Service Unavailable`: System is shutting down
  ```json
  {
    "message": "System is shutting down. Try later."
  }
  ```

---

### Callback Format

After event processing completes, the system sends a POST request to the `callbackUrl`:

**Callback Request:**
```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "eventType": "EMAIL",
  "status": "COMPLETED",
  "processedAt": "2024-01-15T10:30:45.123456Z"
}
```

**Failed Event Callback:**
```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "eventType": "EMAIL",
  "status": "FAILED",
  "processedAt": "2024-01-15T10:30:45.123456Z",
  "errorMessage": "Simulated processing failure"
}
```

**Callback Timeout:** 3 seconds

---

## Processing Times

Different event types have different simulated processing times:

- **EMAIL**: 5 seconds
- **SMS**: 3 seconds
- **PUSH**: 2 seconds

These are configurable in `core/processors.py`:

```python
PROCESSING_TIME = {
    "EMAIL": 5,
    "SMS": 3,
    "PUSH": 2,
}
```

## Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest api/tests/test_event_creation.py
```

### Run with Coverage

```bash
pytest --cov=api --cov=core
```

### Test Categories

- **Event Creation**: Tests API endpoint for creating events
- **Event Validation**: Tests input validation
- **Event Processing**: Tests worker thread processing
- **Event Shutdown**: Tests graceful shutdown behavior
- **Callbacks**: Tests callback delivery

## Deployment

### Production Considerations

1. **Environment Variables**: Use secure secrets management
2. **Database**: Configure PostgreSQL connection pooling
3. **Workers**: Adjust Gunicorn workers based on load
4. **Logging**: Implement proper logging (currently callbacks are silently handled)
5. **Monitoring**: Add health checks and metrics
6. **Error Handling**: Enhance callback error logging
7. **Security**: Add authentication/authorization
8. **Rate Limiting**: Implement rate limiting for API endpoints

### Gunicorn Configuration

Default command:
```bash
gunicorn app.wsgi:application --bind 0.0.0.0:8080
```

Recommended for production:
```bash
gunicorn app.wsgi:application \
  --bind 0.0.0.0:8080 \
  --workers 4 \
  --threads 2 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
```

## Graceful Shutdown

The system supports graceful shutdown:

1. **Signal Handling**: Responds to SIGINT (Ctrl+C) and SIGTERM
2. **Shutdown Flag**: Sets `shutdown_event` flag
3. **New Events**: API rejects new events with 503 status
4. **In-Flight Events**: Workers complete processing before stopping
5. **Queue Draining**: Workers process remaining queue items

## Future Enhancements

- [ ] Retry mechanism for failed events
- [ ] Priority queues for urgent events
- [ ] Event status query endpoint
- [ ] Webhook authentication
- [ ] Metrics and monitoring dashboard
- [ ] Horizontal scaling support
- [ ] Message broker integration (RabbitMQ, Redis)
- [ ] Event filtering and search
- [ ] Batch event processing
- [ ] Rate limiting per client

## License

[Specify your license here]

## Contributing

[Add contribution guidelines here]

## Support

[Add support information here]

