# Voice-First Property Management Assistant

## Problem Statement

Property management companies receive hundreds of repetitive tenant requests every day.

Examples:

* My AC is not working.
* What is the status of my maintenance request?
* When will the technician arrive?
* How do I report a water leak?
* What is covered under maintenance policy?

Most existing solutions require tenants to:

* Log into portals
* Fill long forms
* Call support centers
* Wait for manual responses

This creates a poor customer experience.

---

# Solution

Build a Voice-First Property Management Assistant that allows tenants to interact naturally using voice.

The assistant can:

1. Answer maintenance policy questions.
2. Create maintenance tickets.
3. Check ticket status.
4. Explain next steps.
5. Provide voice responses.

The goal is to make customer support conversational and effortless.

---

# Demo Scenario

## Scenario 1

User:

"My AC stopped working."

Assistant:

"I can create a maintenance ticket. When did the issue start?"

User:

"This morning."

Assistant:

"Your maintenance request has been created. Ticket ID MT-101."

---

## Scenario 2

User:

"What is the status of my ticket MT-101?"

Assistant:

"Your ticket is assigned to technician Michael. Expected visit tomorrow between 10 AM and 12 PM."

---

## Scenario 3

User:

"Does the maintenance policy cover plumbing leaks?"

Assistant searches policy documents and answers using RAG.

---

# Architecture

Tenant Voice
↓
Whisper STT
↓
Groq LLM
↓
Intent Detection
↓
-

|                      |
RAG                Ticket System
|                      |
FAISS              SQLite
|                      |
Answer           Create/Update
↓
Voice Response

---

# Technology Stack

## Frontend

* Next.js
* Tailwind CSS
* Web Speech API

## Backend

* FastAPI
* LangChain

## AI Models

### Speech To Text

Whisper

Model:
openai/whisper-small

### LLM

Groq API

Model:
llama-3.3-70b-versatile

Alternative:
llama3-8b-8192

### Embeddings

BAAI/bge-small-en-v1.5

### Vector Database

FAISS

### Text To Speech

Browser SpeechSynthesis API

No external service required.

---

# Folder Structure

project/

├── frontend/

├── backend/

├── data/

│   ├── maintenance_policy.txt

│   ├── emergency_guide.txt

│   └── faq.txt

├── database/

│   └── tickets.db

├── vector_store/

└── README.md

---

# Dummy Documents

## maintenance_policy.txt

Air conditioner repairs are covered under standard maintenance.

Tenant-caused damage is not covered.

Emergency plumbing leaks are covered.

Cosmetic damages are not covered.

Expected response time is 24 hours.

---

## emergency_guide.txt

Emergency issues include:

* Water leaks
* Electrical failures
* Gas leakage

Emergency tickets receive priority handling.

---

## faq.txt

Q: How do I report an issue?

A: Use the voice assistant or maintenance portal.

Q: How long does maintenance take?

A: Usually within 24-48 hours.

Q: Can I track my ticket?

A: Yes using the ticket ID.

---

# Dummy Ticket Data

tickets.json

[
{
"id":"MT-101",
"tenant":"John Smith",
"issue":"AC not working",
"status":"Assigned",
"technician":"Michael",
"eta":"Tomorrow 10 AM"
},
{
"id":"MT-102",
"tenant":"Sarah Lee",
"issue":"Water leakage",
"status":"In Progress",
"technician":"Robert",
"eta":"Today 4 PM"
}
]

---

# Intent Detection

The LLM should classify requests into:

1. CREATE_TICKET
2. CHECK_STATUS
3. POLICY_QUESTION
4. GENERAL_FAQ

Examples:

"My AC stopped working"

→ CREATE_TICKET

"What's my ticket status?"

→ CHECK_STATUS

"Does maintenance cover leaks?"

→ POLICY_QUESTION

---

# MVP Features

## Feature 1

Voice Input

Record user voice.

Convert to text using Whisper.

---

## Feature 2

RAG Search

Search policy documents.

Generate contextual answer.

---

## Feature 3

Ticket Creation

Store ticket in SQLite.

Generate ticket ID.

Return confirmation.

---

## Feature 4

Status Lookup

Retrieve ticket details.

Return status.

---

## Feature 5

Voice Output

Speak generated response.

---

# Judging Pitch

Traditional property management systems require forms, portals, and support calls.

Our solution provides a voice-first customer experience where tenants can report issues, track maintenance requests, and understand policies through natural conversation.

Benefits:

* Faster issue reporting
* Reduced support workload
* Improved customer satisfaction
* Accessible for non-technical users

---

# Stretch Goal

Sentiment Detection

If tenant is frustrated:

"This is the third time my AC has failed."

Assistant automatically marks ticket as High Priority.

---

# Phase 6 (Post-MVP Upgrade)

Sentiment-aware priority escalation for maintenance intake:

1. Detect frustration cues in incoming issue text (example: \"third time\", \"again\", \"frustrated\").
2. Auto-mark newly created tickets as `High` priority when frustration score crosses threshold.
3. Include escalation confirmation in assistant response.
4. Add tests validating both escalated and non-escalated ticket creation paths.

---

# Deployment

Frontend:

Vercel

Backend:

Render

Database:

SQLite

Vector Store:

FAISS persisted locally

Environment Variables:

GROQ_API_KEY

---

# Success Criteria

* Voice conversation works.
* Ticket creation works.
* Ticket status lookup works.
* RAG answers policy questions.
* Application deployed publicly.

This is sufficient for a hackathon demo and can be implemented within 3 hours.
