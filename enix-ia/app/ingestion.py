# Fichier : app/ingestion.py (Version 2.1 - Ingestion par Paquets)

import os
import re
import shutil
import time
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
# MODIFICATION : On utilise le package le plus récent
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

# --- Configuration ---
APP_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(APP_DIR)
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "contenu_brut")
DB_PATH = os.path.join(PROJECT_ROOT, "db")
MODEL_NAME = "mistral"
# MODIFICATION : Taille des paquets pour l'envoi à Ollama
BATCH_SIZE = 100

# --- Fonctions de Nettoyage (inchangées) ---
def clean_text(text: str) -> str:
    # ... (le code de cette fonction reste le même)
    text = re.sub(r'[\*•]', '-', text)
    text = text.replace('-\n', '')
    text = re.sub(r'\n\s*\n', '\n', text)
    generic_phrases = ["cliquez ici pour en savoir plus", "contactez-nous dès aujourd'hui", "offre à durée limitée"]
    for phrase in generic_phrases:
        text = re.sub(phrase, "", text, flags=re.IGNORECASE)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()

def process_documents(docs: list[Document]) -> list[Document]:
    # ... (le code de cette fonction reste le même)
    processed_docs = []
    for doc in docs:
        cleaned_content = clean_text(doc.page_content)
        metadata = doc.metadata
        filename = metadata.get("source", "")
        if "boutique" in filename: metadata["category"] = "product"
        elif "service" in filename or "company" in filename: metadata["category"] = "service"
        else: metadata["category"] = "general"
        processed_docs.append(Document(page_content=cleaned_content, metadata=metadata))
    return processed_docs

# --- Script Principal (MODIFIÉ) ---
def main():
    print("🚀 Démarrage de la pipeline d'ingestion robuste (v2.1)...")

    if os.path.exists(DB_PATH):
        print(f"🧹 Nettoyage de l'ancienne base : '{DB_PATH}'...")
        shutil.rmtree(DB_PATH)

    loader = DirectoryLoader(DATA_PATH, glob="*.txt", loader_cls=TextLoader, loader_kwargs={'encoding': 'utf-8'})
    docs = loader.load()
    if not docs:
        print(f"❌ Aucun document trouvé dans '{DATA_PATH}'."); return
    
    print(f"✅ {len(docs)} documents bruts chargés.")
    processed_docs = process_documents(docs)
    print("✅ Documents nettoyés.")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = text_splitter.split_documents(processed_docs)
    print(f"✅ Documents découpés en {len(chunks)} chunks.")

    print(f"\n🧠 Création des embeddings et stockage par paquets de {BATCH_SIZE}...")
    embeddings = OllamaEmbeddings(model=MODEL_NAME)
    
    # MODIFICATION MAJEURE : Ingestion par paquets
    total_chunks = len(chunks)
    for i in range(0, total_chunks, BATCH_SIZE):
        batch = chunks[i:i + BATCH_SIZE]
        
        # Le premier paquet crée la base de données
        if i == 0:
            vectorstore = Chroma.from_documents(
                documents=batch,
                embedding=embeddings,
                persist_directory=DB_PATH
            )
        # Les paquets suivants ajoutent des documents à la base existante
        else:
            vectorstore.add_documents(batch)
        
        print(f"  -> Paquet {i // BATCH_SIZE + 1}/{(total_chunks + BATCH_SIZE - 1) // BATCH_SIZE} traité ({len(batch)} chunks).")
        # Petite pause pour laisser le serveur Ollama respirer
        time.sleep(2)
    
    print("\n🎉 Pipeline d'ingestion terminée avec succès !")
    print(f"✅ Base de données persistée dans '{DB_PATH}'.")

if __name__ == "__main__":
    main()