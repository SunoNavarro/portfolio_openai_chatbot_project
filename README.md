# AI Customer Support Chatbot – OpenAI Portfolio Project

A portfolio-ready chatbot backend built with **FastAPI** and the **OpenAI API**.

This project simulates an AI assistant for a freelance software developer or small business. It answers customer questions using a local business knowledge base and can capture leads.

The project is intentionally simple, but attractive enough to show to potential freelance clients.

**Repository:** [github.com/SunoNavarro/portfolio_openai_chatbot_project](https://github.com/SunoNavarro/portfolio_openai_chatbot_project)

## Business use case

Small businesses often receive repetitive questions about pricing, delivery times, services and maintenance.

This chatbot can:

- answer common customer questions
- reduce manual support work
- qualify leads
- explain services
- connect to a CRM, email system or database
- be embedded into a website

## Features

- FastAPI backend
- OpenAI API integration
- Local knowledge base
- Simple retrieval step before answering
- Deterministic fallback when no API key is configured
- Lead capture endpoint
- Lightweight web demo at `/demo`
- Swagger documentation at `/docs`
- Tests included
- Docker support

## Tech stack

- Python
- FastAPI
- OpenAI Python SDK
- Pydantic
- HTML/CSS/JavaScript demo
- Pytest

## Project structure

```text
portfolio_openai_chatbot_project/
├── app/
│   ├── main.py
│   ├── chatbot.py
│   ├── knowledge_base.py
│   └── schemas.py
├── data/
│   └── knowledge_base.json
├── frontend/
│   └── index.html
├── tests/
│   └── test_chatbot_api.py
├── .env.example
├── requirements.txt
└── README.md
```

## How to run it

Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy the environment file:

```bash
cp .env.example .env
```

On Windows (Command Prompt or PowerShell):

```bash
copy .env.example .env
```

Add your OpenAI API key to `.env`:

```text
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Open the demo:

```text
http://127.0.0.1:8000/demo
```

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Example request

```http
POST /chat
Content-Type: application/json

{
  "message": "How much does an AI chatbot cost?",
  "customer_name": "Alex"
}
```

Example response:

```json
{
  "answer": "Hi Alex, our automation packages start at 300 EUR...",
  "sources": [
    {
      "title": "Pricing",
      "content": "Our automation packages start at 300 EUR..."
    }
  ],
  "used_openai": true
}
```

## Running without an API key

The project includes a deterministic fallback answer system. This means the demo still works even if `OPENAI_API_KEY` is not configured.

This is useful for portfolio reviewers because they can run the project immediately.

## Running tests

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

## How this can be adapted for clients

This project can be extended with:

- website widget integration
- CRM integration
- email notifications
- WhatsApp or Telegram integration
- database-backed conversations
- user authentication
- vector search with embeddings
- admin dashboard
- analytics on customer questions
- multilingual support

## Portfolio positioning

**AI Customer Support Chatbot with FastAPI and OpenAI**

> I build AI chatbots that answer customer questions using your business knowledge base, capture leads and integrate with your existing tools. This example uses FastAPI, OpenAI and a local knowledge base to create a simple but practical customer support assistant.
