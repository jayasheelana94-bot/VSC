# Database Setup

This project uses MongoDB to store customer conversations and tickets.

## Installation

1. Download and install MongoDB from [mongodb.com](https://www.mongodb.com/try/download/community).

2. Start MongoDB service: `mongod`

## Collections

- `conversations`: Stores conversation history with messages.

- `tickets`: Stores escalated issues.

No predefined schema; documents are stored as per the Pydantic models.

## Indexes

Consider adding indexes on `customer_id` in conversations for faster queries.

Example: `db.conversations.createIndex({ "customer_id": 1 })`