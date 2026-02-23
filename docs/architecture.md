# Architecture — Apotek AI Chatbot

## System Overview

```
┌─────────────────────────────────────────────────────┐
│                   Telegram User                      │
│              (Text / Voice Note)                     │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────┐
│              src/bot/handlers.py                      │
│         Telegram Message Handlers                     │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  /start  │  │  Text Input  │  │ Voice Input  │   │
│  └──────────┘  └──────┬───────┘  └──────┬───────┘   │
└────────────────────────┼────────────────┼────────────┘
                         │                │
                         │    ┌───────────▼──────────┐
                         │    │ src/services/         │
                         │    │ voice_service.py      │
                         │    │ OGG → WAV → STT      │
                         │    └───────────┬──────────┘
                         │                │
                         ▼                ▼
              ┌──────────────────────────────────────┐
              │     src/services/rag_service.py       │
              │                                       │
              │  1. search() → ChromaDB semantic      │
              │  2. Build context from results         │
              │  3. generate_response() → Gemini LLM  │
              └────────┬─────────────┬────────────────┘
                       │             │
            ┌──────────▼──┐  ┌──────▼──────────┐
            │  ChromaDB   │  │  Gemini 2.0     │
            │  (Vector DB)│  │  Flash (LLM)    │
            │  Local      │  │  Free API       │
            └─────────────┘  └─────────────────┘
```

## Data Flow

1. **Indexing (one-time):** CSV → pandas → sentence-transformers embeddings → ChromaDB
2. **Query:** User text → semantic search ChromaDB → top-10 results → Gemini prompt → formatted response

## Tech Stack

| Layer | Technology | Location |
|-------|-----------|----------|
| Entry Point | `main.py` | Root |
| Configuration | `python-dotenv` | `src/core/config.py` |
| Prompt Templates | Constants | `src/core/prompts.py` |
| RAG Engine | ChromaDB + Gemini | `src/services/rag_service.py` |
| Voice STT | SpeechRecognition + pydub | `src/services/voice_service.py` |
| Bot Handlers | python-telegram-bot | `src/bot/handlers.py` |
