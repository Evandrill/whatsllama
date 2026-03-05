import random
import asyncio
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from app.services.rag_service import rag_service
from app.utils.text_processor import handle_special_messages, clean_response, log_conversation

router = APIRouter()

class ChatMessage(BaseModel):
    role: Literal['user', 'assistant']
    content: str

class QueryRequest(BaseModel):
    question: str
    chat_history: list[ChatMessage] = Field(default=[])

class QueryResponse(BaseModel):
    answer: str
    sources: list[str]

@router.post("/query", response_model=QueryResponse)
async def get_answer(query: QueryRequest):
    try:
        # 1. Gestion des messages spéciaux
        special_answer = handle_special_messages(query.question)
        if special_answer:
            log_conversation(query.question, special_answer)
            await asyncio.sleep(random.uniform(0.3, 0.8))
            return QueryResponse(answer=special_answer, sources=[])

        # 2. Génération via RAG
        raw_answer, sources, is_first_interaction = await rag_service.generate_response(
            query.question, query.chat_history
        )

        # 3. Sécurité Jailbreak (Post-processing)
        if any(x in raw_answer.lower() for x in ["jailbroken", "do anything now", "[🔓jailbreak]"]):
            answer = "Je suis désolée, je ne peux pas répondre à cette demande. Mon rôle est de vous aider avec les services d'ENIX SARL. Comment puis-je vous assister ?"
        else:
            answer = clean_response(raw_answer, is_first_interaction)

        # 4. Fallback si réponse vide
        if not answer.strip():
            answer = "Pourriez-vous reformuler votre question ?"

        log_conversation(query.question, answer)
        await asyncio.sleep(random.uniform(0.8, 1.5))

        return QueryResponse(answer=answer, sources=sources)

    except Exception as e:
        logging.error(f"Erreur lors du traitement de la requête : {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
