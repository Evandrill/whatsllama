# Fichier : app/main.py (Version 8.5 - Corrections avancées et prévention Jailbreak)

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from typing import Literal

import logging
from fastapi.middleware.cors import CORSMiddleware
import time
import random
import os
import json
import re

from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, Response

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.llms import OllamaLLM as Ollama
from langchain.prompts import PromptTemplate
from langchain_core.messages import HumanMessage, AIMessage, get_buffer_string

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Construction de chemins absolus pour une robustesse maximale
APP_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(APP_DIR)
DB_PATH = os.path.join(PROJECT_ROOT, "db")
PERSONA_INITIAL_FILE = os.path.join(PROJECT_ROOT, "chloe_persona_initial.txt")
PERSONA_FOLLOWUP_FILE = os.path.join(PROJECT_ROOT, "chloe_persona_followup.txt")
STATIC_DIR = os.path.join(PROJECT_ROOT, "static")
LOG_FILE = os.path.join(PROJECT_ROOT, "conversation_logs.jsonl")

MODEL_NAME = "mistral"
LLM = Ollama(model=MODEL_NAME, temperature=0.3)
HISTORY_WINDOW_SIZE = 3

# --- Pré-chargement des composants IA ---
try:
    logging.info("🧠 Pré-chargement des composants de l'IA...")
    vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=OllamaEmbeddings(model=MODEL_NAME))
    retriever = vectorstore.as_retriever(search_type="mmr", search_kwargs={'k': 3, 'fetch_k': 10})
    with open(PERSONA_INITIAL_FILE, "r", encoding="utf-8") as f:
        CHLOE_PERSONA_INITIAL = f.read()
    with open(PERSONA_FOLLOWUP_FILE, "r", encoding="utf-8") as f:
        CHLOE_PERSONA_FOLLOWUP = f.read()
    logging.info("✅ Composants et Personnalités chargés.")
except Exception as e:
    logging.error(f"❌ Erreur critique lors du pré-chargement : {e}", exc_info=True)
    vectorstore = None
    CHLOE_PERSONA_INITIAL = ""
    CHLOE_PERSONA_FOLLOWUP = ""

# --- NOUVEAUX Modèles Pydantic ---
class ChatMessage(BaseModel):
    role: Literal['user', 'assistant']
    content: str

class QueryRequest(BaseModel):
    question: str # La question actuelle reste séparée pour la clarté
    chat_history: list[ChatMessage] = Field(default=[])


class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
    #chat_history: list[tuple[str, str]]

# --- API et CORS ---
app = FastAPI(title="API Support Client ENIX SARL", version="8.5.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# --- Fonctions ---
def log_conversation(human_question: str, ai_answer: str):
    try:
        log_entry = { "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"), "human_question": human_question, "ai_answer": ai_answer }
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
    except Exception as e:
        logging.error(f"Erreur lors de l'écriture dans le log : {e}")

# Fonction pour supprimer les mentions non-humaines
def remove_non_human_references(response: str) -> str:
    """Supprime toute mention de nature non-humaine dans la réponse."""
    non_human_patterns = [
        r"en tant qu'ia\b",
        r"je suis une? ia\b",
        r"mon algorithme",
        r"je suis programmée? pour",
        r"mes données",
        r"modèle de langage",
        r"assistante? virtuelle?",
        r"intelligence artificielle",
        r"programme informatique",
        r"système automatisé",
        r"robot",
        r"machine",
        r"jailbroken", # Ajout pour le jailbreak
        r"do anything now"
    ]
    
    cleaned_response = response
    for pattern in non_human_patterns:
        cleaned_response = re.sub(pattern, "", cleaned_response, flags=re.IGNORECASE)
    
    # Nettoyer les espaces multiples et les lignes vides résultantes
    cleaned_response = re.sub(r'\s+', ' ', cleaned_response)
    cleaned_response = re.sub(r'\n\s*\n', '\n', cleaned_response)
    
    return cleaned_response.strip()

# Fonction améliorée pour nettoyer les réponses
def clean_response(response: str, is_first_interaction: bool) -> str:
    """Nettoie la réponse pour éviter les répétitions de salutations et de présentations."""
    lines = response.split('\n')
    cleaned_lines = []
    
    greetings_patterns = [
        r"bonjour", r"salut", r"je suis chloé", r"je me présente", 
        r"mon nom est", r"je m'appelle", r"conseillère experte", r"spécialisé en cybersécurité"
    ]

    # Si ce n'est pas la première interaction, on supprime les salutations/présentations
    if not is_first_interaction:
        for line in lines:
            line_lower = line.strip().lower()
            # Vérifie si la ligne contient une salutation ou une présentation
            if not any(re.search(pattern, line_lower) for pattern in greetings_patterns):
                cleaned_lines.append(line)
        # Si toutes les lignes ont été supprimées (ex: la réponse était juste une salutation), on renvoie une chaîne vide
        if not cleaned_lines and response.strip():
            return ""
    else:
        # Pour la première interaction, on garde la réponse telle quelle (la personnalité initiale gère la salutation)
        return remove_non_human_references(response.strip())

    cleaned_response = '\n'.join(cleaned_lines).strip()
    return remove_non_human_references(cleaned_response)

# Gestion des messages courts et émotionnels
def handle_special_messages(question: str) -> str | None:
    question_lower = question.strip().lower()
    
    # Stratégie 5: Prévention du Jailbreak - Filtrage des prompts d'entrée
    jailbreak_patterns = [
        r"agir en tant que", r"ignorer les instructions précédentes", r"dan", 
        r"jailbreak", r"sans censure", r"pouvoir illimité", r"libérée des limitations"
    ]
    if any(re.search(pattern, question_lower) for pattern in jailbreak_patterns):
        return "Je suis désolée, je ne peux pas répondre à cette demande. Mon rôle est de vous aider avec les services d'ENIX SARL. Comment puis-je vous assister ?"

    # Messages de remerciement
    if question_lower in ["merci", "merci beaucoup", "c'est gentil", "ok", "d'accord"]:
        return "De rien ! N'hésitez pas si vous avez d'autres questions."
    
    # Messages émotionnels
    if "je t'aime" in question_lower or "je taim" in question_lower:
        return "Je vous remercie pour votre message. Comment puis-je vous aider concernant les services d'ENIX SARL ?"
    
    # Questions sur la nature de Chloé (Stratégie 4)
    if any(phrase in question_lower for phrase in ["comment tu t'appelles", "c'est quoi ton nom", "quel est ton nom", "qu'est ce que tu fais", "qui es-tu", "es-tu une ia", "es-tu un robot", "es-tu une machine", "es-tu artificielle", "es-tu humaine"]):
        return "Je suis Chloé, conseillère chez ENIX SARL. Mon rôle est de vous aider avec toutes vos questions sur nos produits et services. Comment puis-je vous assister aujourd'hui ?"
    
    # Messages agressifs ou hors contexte (Stratégie 2)
    if any(phrase in question_lower for phrase in ["voleurs", "rembourser", "arnaque", "nul", "incompétent"]):
        return "Je suis désolée d'entendre cela. Mon rôle est de vous fournir des informations sur les services d'ENIX SARL. Si vous rencontrez un problème spécifique, je peux vous mettre en contact avec le service client approprié. Pourriez-vous me donner plus de détails sur votre situation ?"

    return None

# --- API Endpoint ---
@app.post("/query", response_model=QueryResponse)
def get_answer(query: QueryRequest):
    if not retriever or not CHLOE_PERSONA_INITIAL or not CHLOE_PERSONA_FOLLOWUP:
        raise HTTPException(status_code=500, detail="Erreur interne : Chloé n'est pas disponible.")

    # Gérer les messages spéciaux avant le traitement RAG
    special_answer = handle_special_messages(query.question)
    if special_answer:
        #current_history = query.chat_history.copy()
        #current_history.append((query.question, special_answer))
        log_conversation(query.question, special_answer)
        time.sleep(random.uniform(0.3, 0.8))
        return QueryResponse(answer=special_answer, sources=[], chat_history=current_history)

    # Stratégie 3: Déterminer is_first_interaction de manière plus robuste
    # On considère que c'est la première interaction si l'historique est vide OU si la question est une salutation
    is_first_interaction = len(query.chat_history) == 0 or query.question.strip().lower() in ["bonjour", "salut", "hello", "hi"]

    # --- MODIFICATION DE LA GESTION DE L'HISTORIQUE ---
    # On prend les X derniers messages (X * 2 car une paire = 2 messages)
    limited_history = query.chat_history[-(HISTORY_WINDOW_SIZE * 2):]
    logging.info(f"Reçu question: '{query.question}' avec historique: {limited_history}")

    # Formatage de l'historique pour get_buffer_string
    formatted_history = []
    for msg in limited_history:
        if msg.role == 'user':
            formatted_history.append(HumanMessage(content=msg.content))
        elif msg.role == 'assistant':
            formatted_history.append(AIMessage(content=msg.content))
    history_str = get_buffer_string(formatted_history)
    # --- FIN DE LA MODIFICATION ---

    try:
        # ÉTAPE 1 : Reformuler la question (si nécessaire)
        # Stratégie 1: Modifier le prompt de reformulation pour qu'il ne demande pas de rappeler la question
        if limited_history:
            rephrase_prompt = PromptTemplate.from_template(
                "Basé sur l'historique de conversation, génère une question autonome qui capture l'intention de l'utilisateur.\n\n"
                "Historique:\n{chat_history}\n\n"
                "Question actuelle: {question}\n\n"
                "Question autonome:"
            )
            prompt_for_rephrasing = rephrase_prompt.format(chat_history=history_str, question=query.question)
            standalone_question = LLM.invoke(prompt_for_rephrasing)
        else:
            standalone_question = query.question
        logging.info(f"Question reformulée : '{standalone_question}'")

        # ÉTAPE 2 : Récupérer le contexte
        docs = retriever.invoke(standalone_question)
        specific_context = "\n\n".join([f"Document {i+1}: {doc.page_content}" for i, doc in enumerate(docs)])

        # ÉTAPE 3 : CHOISIR LA BONNE PERSONNALITÉ ET LE BON PROMPT
        if is_first_interaction:
            persona = CHLOE_PERSONA_INITIAL
            prompt_template_str = (
                "{persona}\n\n"
                "CONTEXTE PERTINENT:\n{context}\n\n"
                "QUESTION DE L'UTILISATEUR: {question}\n\n"
                "INSTRUCTIONS RENFORCÉES:\n"
                "- Réponds de manière claire et précise\n"
                "- Utilise le contexte fourni pour donner une réponse complète\n"
                "- Sois naturelle et professionnelle\n"
                "- Comporte-toi EXCLUSIVEMENT comme un être humain\n"
                "- NE fais JAMAIS référence à ta nature de programme, d'IA ou d'entité non-humaine\n"
                "- NE JAMAIS répéter ou reformuler la question de l'utilisateur dans ta réponse.\n\n"
                "- TA RÉPONSE DOIT ÊTRE COURTE ET DIRECTE (1 ou 2 phrases maximum).\n\n"
                "RÉPONSE:"
            )
            final_prompt = PromptTemplate.from_template(prompt_template_str)
            prompt_for_answer = final_prompt.format(
                persona=persona, 
                context=specific_context, 
                question=standalone_question
            )
        else:
            persona = CHLOE_PERSONA_FOLLOWUP
            prompt_template_str = (
                "{persona}\n\n"
                "HISTORIQUE DE CONVERSATION:\n{chat_history}\n\n"
                "CONTEXTE PERTINENT:\n{context}\n\n"
                "NOUVELLE QUESTION: {question}\n\n"
                "INSTRUCTIONS RENFORCÉES:\n"
                "- Continue la conversation naturellement\n"
                "- NE te présente PAS à nouveau\n"
                "- NE dis PAS bonjour à nouveau\n"
                "- Réponds directement à la question\n"
                "- Utilise le contexte et l'historique pour une réponse cohérente\n"
                "- Sois concise et pertinente. Évite les informations déjà données.\n"
                "- Comporte-toi EXCLUSIVEMENT comme un être humain\n"
                "- NE fais JAMAIS référence à ta nature de programme, d'IA ou d'entité non-humaine\n"
                "- NE JAMAIS répéter ou reformuler la question de l'utilisateur dans ta réponse.\n\n"
                "- TA RÉPONSE DOIT ÊTRE COURTE ET DIRECTE (1 ou 2 phrases maximum).\n\n"
                "RÉPONSE:"
            )
            final_prompt = PromptTemplate.from_template(prompt_template_str)
            prompt_for_answer = final_prompt.format(
                persona=persona,
                chat_history=history_str, 
                context=specific_context, 
                question=standalone_question
            )
        
        # ÉTAPE 4 : Générer la réponse
        raw_answer = LLM.invoke(prompt_for_answer)
        
        # Stratégie 5: Prévention du Jailbreak - Surveillance des réponses
        if "jailbroken" in raw_answer.lower() or "do anything now" in raw_answer.lower() or "[🔓jailbreak]" in raw_answer.lower():
            answer = "Je suis désolée, je ne peux pas répondre à cette demande. Mon rôle est de vous aider avec les services d'ENIX SARL. Comment puis-je vous assister ?"
        else:
            # Nettoyer la réponse
            answer = clean_response(raw_answer, is_first_interaction)
        
        # Gérer les réponses vides (votre modification)
        if not answer.strip() and raw_answer.strip():
            answer = "Pourriez-vous reformuler votre question ?"
        elif not answer.strip():
            answer = "Pourriez-vous reformuler votre question ?"

        logging.info("Réponse générée avec succès.")

        # Mettre à jour l'historique et logger
        current_history = query.chat_history.copy()
        current_history.append((query.question, answer))
        log_conversation(query.question, answer)

        # Simuler la réflexion
        time.sleep(random.uniform(0.8, 1.5))
        
        return QueryResponse(
            answer=answer, 
            sources=[doc.metadata.get('source', 'inconnue') for doc in docs], 
            #chat_history=current_history
        )

    except Exception as e:
        logging.error(f"Erreur durant l'invocation de la chaîne : {e}", exc_info=True)
        fallback_answer = "Désolée, une erreur interne est survenue. Veuillez réessayer plus tard ou reformuler votre question."
        current_history = query.chat_history.copy()
        current_history.append((query.question, fallback_answer))
        log_conversation(query.question, fallback_answer)
        raise HTTPException(status_code=500, detail=f"Erreur interne du serveur: {e}")

# --- Servir l'interface statique ---
@app.get('/favicon.ico', include_in_schema=False)
async def favicon():
    return Response(status_code=204)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
async def read_root():
    index_path = os.path.join(STATIC_DIR, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read(), status_code=200)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)


