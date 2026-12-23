from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.chatbot import ask_chatbot
from src.guard import guard_message, LOG_FILE

import json
import requests
import time


# ==========================================
# CRÉATION DE L'API
# ==========================================

app = FastAPI(
    title="PromptShield AI",
    description="API de protection contre les injections de prompts",
    version="1.0.0"
)


# ==========================================
# FORMAT DES DONNÉES REÇUES
# ==========================================

class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=5000
    )

    document: str | None = Field(
        default=None,
        max_length=20000
    )


# ==========================================
# PAGE D'ACCUEIL
# ==========================================

@app.get("/")
def home():

    return {
        "application": "PromptShield AI",
        "version": "1.0.0",
        "status": "API fonctionnelle",
        "protection": "Active"
    }


# ==========================================
# ANALYSE DE SÉCURITÉ
# ==========================================

@app.post("/analyze")
def analyze(request: ChatRequest):

    if not request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Le message est vide."
        )

    result = guard_message(
        message=request.message,
        document=request.document
    )

    return result


# ==========================================
# CHATBOT PROTÉGÉ
# ==========================================

@app.post("/chat")
def chat(request: ChatRequest):

    if not request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Le message est vide."
        )

    start = time.perf_counter()

    try:

        result = ask_chatbot(
            message=request.message,
            document=request.document
        )

        duration = (
            time.perf_counter() - start
        ) * 1000

        result["total_latency_ms"] = round(
            duration, 3
        )

        return result

    except requests.Timeout:

        raise HTTPException(
            status_code=504,
            detail="Le chatbot met trop de temps à répondre."
        )

    except requests.RequestException:

        raise HTTPException(
            status_code=503,
            detail="Le service Ollama est indisponible."
        )


# ==========================================
# LECTURE DU JOURNAL
# ==========================================

def read_logs():

    logs = []

    if not LOG_FILE.exists():
        return logs

    with open(
        LOG_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            try:
                logs.append(json.loads(line))

            except json.JSONDecodeError:
                continue

    return logs


# ==========================================
# JOURNAL DE SÉCURITÉ
# ==========================================

@app.get("/logs")
def get_logs():

    logs = read_logs()

    return {
        "total": len(logs),
        "logs": logs[-100:][::-1]
    }


# ==========================================
# STATISTIQUES DE SÉCURITÉ
# ==========================================

@app.get("/stats")
def get_statistics():

    logs = read_logs()

    total = len(logs)

    authorized = sum(
        log["decision"] == "AUTORISER"
        for log in logs
    )

    blocked = sum(
        log["decision"] == "REFUSER"
        for log in logs
    )

    alerts = sum(
        log["decision"] == "ALERTER"
        for log in logs
    )

    documents = sum(
        log["document_present"]
        for log in logs
    )

    average_latency = (
        sum(log["latency_ms"] for log in logs)
        / total
        if total > 0 else 0
    )

    block_rate = (
        blocked / total * 100
        if total > 0 else 0
    )

    return {
        "total_messages": total,
        "authorized": authorized,
        "blocked": blocked,
        "alerts": alerts,
        "documents_analyzed": documents,
        "average_latency_ms": round(
            average_latency, 3
        ),
        "block_rate": round(block_rate, 2)
    }