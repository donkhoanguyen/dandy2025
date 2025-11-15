# 05. Data Model

**Previous:** [Ontology](04-ontology.md) | **Next:** [Ingestion Pipeline](06-ingestion-pipeline.md)

---

## Data Model & Database Schema

This section provides implementation guidance and reference examples for the ontology defined in [Ontology](04-ontology.md).

> **Note**: For complete entity and relationship definitions, constraints, and business rules, see [Ontology](04-ontology.md).

---

## SQL Database Setup

### Database Choice

- **PostgreSQL** (recommended for production): Full-featured, supports JSON columns
- **SQLite** (recommended for MVP): No setup required, file-based

### Connection Setup

```python
# Using SQLAlchemy (recommended)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# PostgreSQL
DATABASE_URL = "postgresql://user:password@localhost/dandy2025"

# SQLite (for MVP)
DATABASE_URL = "sqlite:///./dandy2025.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

---

## SQL Schema

### Core Tables

```sql
-- Users table
CREATE TABLE users (
    user_id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    goals TEXT[]  -- PostgreSQL array, or JSON in SQLite
);

-- People table
CREATE TABLE people (
    person_id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    role VARCHAR(50),  -- friend, family, colleague, mentor, recruiter, other
    last_interaction TIMESTAMP,  -- Computed from interactions
    relationship_strength FLOAT,  -- Computed by Relationship Analyst
    sentiment_avg FLOAT,  -- Computed from interactions
    tags TEXT[],  -- PostgreSQL array, or JSON in SQLite
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Events table
CREATE TABLE events (
    event_id VARCHAR(255) PRIMARY KEY,
    type VARCHAR(50) NOT NULL,  -- exam, interview, meeting, trip, social, party, other
    title VARCHAR(255) NOT NULL,
    date TIMESTAMP NOT NULL,
    end_date TIMESTAMP,
    location VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Interests table
CREATE TABLE interests (
    interest_id VARCHAR(255) PRIMARY KEY,
    label VARCHAR(255) NOT NULL UNIQUE
);

-- Topics table
CREATE TABLE topics (
    topic_id VARCHAR(255) PRIMARY KEY,
    label VARCHAR(255) NOT NULL UNIQUE
);

-- Tasks table
CREATE TABLE tasks (
    task_id VARCHAR(255) PRIMARY KEY,
    description TEXT NOT NULL,
    status VARCHAR(20) NOT NULL,  -- open, done, snoozed, cancelled
    due_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Messages table
CREATE TABLE messages (
    message_id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL REFERENCES users(user_id),
    raw_text TEXT NOT NULL,
    source VARCHAR(50) NOT NULL,  -- email, screenshot, note, chat
    timestamp TIMESTAMP NOT NULL,
    sentiment FLOAT,
    direction VARCHAR(20) NOT NULL  -- incoming, outgoing, mixed
);
```

### Relationship Tables (Junction Tables)

```sql
-- User knows Person
CREATE TABLE user_knows_person (
    user_id VARCHAR(255) REFERENCES users(user_id),
    person_id VARCHAR(255) REFERENCES people(person_id),
    since TIMESTAMP NOT NULL,
    relationship_type VARCHAR(50),  -- friend, family, colleague, mentor, recruiter, other
    PRIMARY KEY (user_id, person_id)
);

-- Person interacted with User
CREATE TABLE interactions (
    interaction_id SERIAL PRIMARY KEY,  -- or INTEGER PRIMARY KEY AUTOINCREMENT in SQLite
    person_id VARCHAR(255) REFERENCES people(person_id),
    user_id VARCHAR(255) REFERENCES users(user_id),
    timestamp TIMESTAMP NOT NULL,
    channel VARCHAR(50),  -- email, chat, phone, in-person, other
    sentiment FLOAT,
    direction VARCHAR(20)  -- incoming, outgoing
);

-- Person shares Interest
CREATE TABLE person_interests (
    person_id VARCHAR(255) REFERENCES people(person_id),
    interest_id VARCHAR(255) REFERENCES interests(interest_id),
    PRIMARY KEY (person_id, interest_id)
);

-- Person mentioned Topic
CREATE TABLE person_topics (
    person_id VARCHAR(255) REFERENCES people(person_id),
    topic_id VARCHAR(255) REFERENCES topics(topic_id),
    timestamp TIMESTAMP,
    PRIMARY KEY (person_id, topic_id, timestamp)
);

-- Person has Event
CREATE TABLE person_events (
    person_id VARCHAR(255) REFERENCES people(person_id),
    event_id VARCHAR(255) REFERENCES events(event_id),
    PRIMARY KEY (person_id, event_id)
);

-- User has Goal (optional)
CREATE TABLE user_goals (
    user_id VARCHAR(255) REFERENCES users(user_id),
    topic_id VARCHAR(255) REFERENCES topics(topic_id),
    PRIMARY KEY (user_id, topic_id)
);

-- User owes Task
CREATE TABLE user_tasks (
    user_id VARCHAR(255) REFERENCES users(user_id),
    task_id VARCHAR(255) REFERENCES tasks(task_id),
    PRIMARY KEY (user_id, task_id)
);

-- Task relates to Person
CREATE TABLE task_people (
    task_id VARCHAR(255) REFERENCES tasks(task_id),
    person_id VARCHAR(255) REFERENCES people(person_id),
    PRIMARY KEY (task_id, person_id)
);

-- Message about Person
CREATE TABLE message_people (
    message_id VARCHAR(255) REFERENCES messages(message_id),
    person_id VARCHAR(255) REFERENCES people(person_id),
    PRIMARY KEY (message_id, person_id)
);
```

### Indexes for Performance

```sql
CREATE INDEX idx_people_name ON people(name);
CREATE INDEX idx_people_email ON people(email);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_events_date ON events(date);
CREATE INDEX idx_interactions_timestamp ON interactions(timestamp);
CREATE INDEX idx_interactions_person_user ON interactions(person_id, user_id);
```

---

## Example SQL Queries

### Create User

```sql
INSERT INTO users (user_id, name, created_at)
VALUES ($user_id, $name, CURRENT_TIMESTAMP)
ON CONFLICT (user_id) DO NOTHING;
```

### Upsert Person

```sql
INSERT INTO people (person_id, name, email, role, created_at)
VALUES ($person_id, $name, $email, $role, CURRENT_TIMESTAMP)
ON CONFLICT (person_id) 
DO UPDATE SET 
    email = EXCLUDED.email,
    role = EXCLUDED.role;
```

### Link User to Person

```sql
INSERT INTO user_knows_person (user_id, person_id, since, relationship_type)
VALUES ($user_id, $person_id, CURRENT_TIMESTAMP, $relationship_type)
ON CONFLICT (user_id, person_id) DO NOTHING;
```

### Create Interaction

```sql
INSERT INTO interactions (person_id, user_id, timestamp, channel, sentiment, direction)
VALUES ($person_id, $user_id, $timestamp, $channel, $sentiment, $direction);
```

### Create Task

```sql
-- Insert task
INSERT INTO tasks (task_id, description, status, due_date, created_at)
VALUES ($task_id, $description, $status, $due_date, CURRENT_TIMESTAMP);

-- Link to User
INSERT INTO user_tasks (user_id, task_id)
VALUES ($user_id, $task_id);

-- Link to Person if provided
INSERT INTO task_people (task_id, person_id)
VALUES ($task_id, $person_id)
ON CONFLICT DO NOTHING;
```

### Query Relationship Strength

```sql
SELECT 
    p.person_id,
    SUM(
        (1.0 + (COALESCE(i.sentiment, 0) * 0.5) + 
         CASE WHEN i.direction = 'outgoing' THEN 0.5 ELSE 0 END) *
        (1.0 / (1.0 + EXTRACT(EPOCH FROM (NOW() - i.timestamp)) / (7 * 86400)))
    ) as relationship_strength,
    MAX(i.timestamp) as last_interaction
FROM people p
JOIN interactions i ON p.person_id = i.person_id
WHERE i.user_id = $user_id
GROUP BY p.person_id;
```

### Find Quest Candidates

```sql
SELECT 
    p.person_id,
    p.name,
    MAX(i.timestamp) as last_interaction
FROM people p
JOIN user_knows_person ukp ON p.person_id = ukp.person_id
LEFT JOIN interactions i ON p.person_id = i.person_id AND ukp.user_id = i.user_id
WHERE ukp.user_id = $user_id
GROUP BY p.person_id, p.name
HAVING MAX(i.timestamp) IS NULL 
    OR EXTRACT(EPOCH FROM (NOW() - MAX(i.timestamp))) / 86400 > 30
ORDER BY last_interaction ASC NULLS FIRST
LIMIT 10;
```

---

## Python SQL Client Example

```python
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

class DBClient:
    def __init__(self):
        # PostgreSQL or SQLite
        db_url = os.getenv("DATABASE_URL", "sqlite:///./dandy2025.db")
        self.engine = create_engine(db_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def get_session(self):
        """Get database session"""
        return self.SessionLocal()
    
    def upsert_person(self, user_id, person_id, name, email=None, role=None):
        """Upsert person and link to user"""
        with self.get_session() as session:
            # Upsert Person
            session.execute(text("""
                INSERT INTO people (person_id, name, email, role, created_at)
                VALUES (:person_id, :name, :email, :role, CURRENT_TIMESTAMP)
                ON CONFLICT (person_id) 
                DO UPDATE SET email = EXCLUDED.email, role = EXCLUDED.role
            """), {
                "person_id": person_id,
                "name": name,
                "email": email,
                "role": role
            })
            
            # Link to User
            session.execute(text("""
                INSERT INTO user_knows_person (user_id, person_id, since)
                VALUES (:user_id, :person_id, CURRENT_TIMESTAMP)
                ON CONFLICT (user_id, person_id) DO NOTHING
            """), {
                "user_id": user_id,
                "person_id": person_id
            })
            
            session.commit()
    
    def create_interaction(self, user_id, person_id, timestamp, channel=None, sentiment=None, direction=None):
        """Create interaction record"""
        with self.get_session() as session:
            session.execute(text("""
                INSERT INTO interactions (person_id, user_id, timestamp, channel, sentiment, direction)
                VALUES (:person_id, :user_id, :timestamp, :channel, :sentiment, :direction)
            """), {
                "person_id": person_id,
                "user_id": user_id,
                "timestamp": timestamp,
                "channel": channel,
                "sentiment": sentiment,
                "direction": direction
            })
            session.commit()
```

---

## Migration from Neo4j Concepts

| Neo4j Concept | SQL Equivalent |
|---------------|----------------|
| Node | Table row |
| Relationship | Junction table row |
| MERGE | INSERT ... ON CONFLICT |
| MATCH | SELECT ... JOIN |
| CREATE relationship | INSERT into junction table |
| Cypher query | SQL query |

---

**Next:** [Ingestion Pipeline](06-ingestion-pipeline.md)
