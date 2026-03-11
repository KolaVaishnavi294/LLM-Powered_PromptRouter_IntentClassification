# LLM-Powered Prompt Router for Intent Classification

This project implements an intelligent intent-based routing system using a "Classify, then Respond" pattern. It leverages Google Gemini to detect user intent and delegate requests to specialized expert personas.

## Features
- **Two-Step Routing**: First classifies intent, then routes to an expert.
- **Expert Personas**: Specialized prompts for Code, Data, Writing, and Career advice.
- **Graceful Error Handling**: Defaults to an 'unclear' intent if classification fails or confidence is low (< 0.7).
- **JSONL Logging**: Automatically logs all interactions to `route_log.jsonl`.
- **Containerized**: Easy deployment using Docker and Docker Compose.

## System Architecture

The router uses a **"Classify, then Respond"** pattern with an exhaustive fallback mechanism to handle Gemini API free-tier quotas:

1.  **Model Pooling**: Both classification and expert response generation utilize a pool of 10+ different Gemini models (e.g., `gemini-2.0-flash`, `gemini-1.5-pro`).
2.  **Exhaustive Fallback**: If a request fails due to quota limits (429 errors), the system automatically iterates through the model pool until a successful response is generated.
3.  **Classifier**: Detects labels (`code`, `data`, `writing`, `career`, `unclear`) and confidence using a rotated model.
4.  **Expert Personas**: Maps detected labels to specialized system prompts.

## Setup Instructions

### 1. Prerequisites
- Docker and Docker Compose installed.
- A Google Gemini API Key.

### 2. Environment Configuration
Create a `.env` file in the root directory based on `.env.example`:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Running with Docker (Recommended)
```bash
docker-compose up --build
```

### 4. Running Locally
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## Supported Intents
- **Code Expert**: Technical, production-quality code and explanations.
- **Data Analyst**: Statistical insights and visualization suggestions.
- **Writing Coach**: Feedback on clarity and tone (does not rewrite).
- **Career Advisor**: Actionable career advice and clarifying questions.
- **Unclear**: Asked when intent is ambiguous or confidence is low.

## Files
- `main.py`: Entry point for testing the 15+ required messages.
- `router.py`: Core logic for classification, routing, and logging.
- `prompts.py`: Configuration file for system prompts.
- `route_log.jsonl`: Output log file generated after running.
