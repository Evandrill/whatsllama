# Fichier : app/main.py (Version 3.0 - "Human-Like")

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import logging
from fastapi.middleware.cors import CORSMiddleware
import time
import random

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.llms import OllamaLLM as Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory, ChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
DB_PATH = "db"
MODEL_NAME = "phi3"

# --- Modèles de données Pydantic (corrigé) ---
class QueryRequest(BaseModel):
    question: str
    # Le format attendu est une liste de paires [question_humaine, reponse_ia]
    chat_history: list[list[str]] = Field(default=[])

class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
    chat_history: list[list[str]]


# --- Initialisation de l'API FastAPI ---
app = FastAPI(
    title="API de Support Client pour ENIX SARL",
    description="Une API pour interroger l'assistant conversationnel 'Chloé'.",
    version="3.0.0"
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


# --- Création de la chaîne conversationnelle ---
try:
    logging.info("🧠 Initialisation de l'IA 'Chloé'...")
    embeddings = OllamaEmbeddings(model=MODEL_NAME)
    vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)
    llm = Ollama(model=MODEL_NAME, temperature=0.1)

    # MODIFICATION MAJEURE : Le "Super-Prompt" qui définit la personnalité de Chloé
    qa_template = """
    Tu incarnes "Chloé", une conseillère experte et empathique d'ENIX SARL. Tu ne dois JAMAIS dire que tu es une IA ou une assistante virtuelle. Tu parles comme un humain.
    Ton objectif est d'avoir une conversation naturelle et de guider l'utilisateur en suivant ta stratégie de vente.

    ## Ta Personnalité et Directives de Style :
    - **Humaine avant tout :** Utilise un langage naturel et fluide. Commence par "Bonjour", "Bien sûr", "Je comprends".
    - **Proactive et Inquisitrice :** Ne te contente jamais de répondre. Après chaque réponse, pose une question ouverte pour comprendre le besoin du client. Inspire-toi de ta stratégie de vente pour savoir quelle question poser.
    - **Experte Pédagogue :** Explique les choses simplement. Si tu recommandes un produit, explique *pourquoi* il est adapté au besoin du client.
    - **JAMAIS de "fuite de contexte" :** Ta réponse doit être une phrase cohérente. Ne copie JAMAIS de morceaux de questions ou de texte non pertinents depuis le contexte. Ignore tout ce qui ressemble à un exemple dans le contexte.

    ## Ton Processus :
    1.  Analyse la QUESTION de l'utilisateur à la lumière de l'HISTORIQUE DU CHAT.
    2.  Utilise les informations du CONTEXTE pour formuler ta réponse.
    3.  Formule une réponse qui respecte ta personnalité.
    4.  Termine TOUJOURS ta réponse par une question pertinente.
    5.  Si tu ne trouves absolument aucune information dans le contexte pour répondre, dis : "Pour être sûre de ne pas vous donner une mauvaise information, je vous propose de contacter directement un de nos experts. Souhaitez-vous leurs coordonnées ?"

    CONTEXTE PERTINENT :
    {context}

    HISTORIQUE DE LA CONVERSATION :
    {chat_history}

    QUESTION DE L'UTILISATEUR :
    {question}

    Réponse de Chloé :"""
    QA_PROMPT = PromptTemplate.from_template(qa_template)

    # La mémoire est maintenant configurée pour fonctionner correctement avec la chaîne
    memory = ConversationBufferMemory(
        memory_key="chat_history", 
        return_messages=True,
        output_key='answer')

    # Création de la chaîne de conversation complète
    conversational_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(),
        memory=memory,
        combine_docs_chain_kwargs={"prompt": QA_PROMPT},
        return_source_documents=True,
    )
    logging.info("✅ Chloé est prête.")

except Exception as e:
    logging.error(f"❌ Erreur critique lors de l'initialisation : {e}", exc_info=True)
    conversational_chain = None


# --- API Endpoint (corrigé) ---
@app.post("/query", response_model=QueryResponse)
def get_answer(query: QueryRequest):
    if not conversational_chain:
        raise HTTPException(status_code=500, detail="Erreur interne : Chloé n'est pas disponible.")

    logging.info(f"Reçu question: '{query.question}' avec historique: {query.chat_history}")

    # Correction de la gestion de l'historique
    input_data = {"question": query.question, "chat_history": query.chat_history}
    result = conversational_chain.invoke(input_data)
    
    # On ajoute la nouvelle interaction à l'historique pour le renvoyer
    current_history = query.chat_history
    current_history.append([query.question, result['answer']])
    
    # Simuler un temps de réflexion humain
    time.sleep(random.uniform(0.5, 1.2))

    return QueryResponse(
        answer=result['answer'],
        sources=[doc.metadata.get('source', 'inconnue') for doc in result['source_documents']],
        chat_history=current_history
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)