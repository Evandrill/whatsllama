# Projet IA de Support Client pour ENIX SARL

1. Description

Ce projet contient le code source d'un assistant IA conçu pour répondre automatiquement aux demandes des clients d’ENIX SARL 
en fournissant des réponses précises et adaptées. L’IA doit adopter un style « human
like » et ne présenter aucune erreur visible.

L'architecture est 100% auto-hébergée pour garantir une confidentialité et une souveraineté totales des données, conformément aux exigences.

2. Prérequis

Avant de lancer le projet, assurez-vous d'avoir installé les outils suivants :
- Python 3.9+
- Git
- [Ollama](https://ollama.com/)

3. Installation

	i. Clonez le dépôt :
    		comande bash:
    		git clone <URL_DU_DEPOT_GIT>
    		cd enix-ia
    

	ii.  Créez et activez un environnement virtuel :
    		comande bash:
    		python -m venv venv
    		# Sur macOS/Linux:
    		source venv/bin/activate
    		# Sur Windows:
    		.\venv\Scripts\activate
    

	iii. Installez les dépendances Python :
    		comande bash:
    		pip install -r requirements.txt
    
    		Note : Le fichier "requirements.txt" sera créé avec les librairies nécessaires.

	iv.  Téléchargez le modèle de langage via Ollama :
    		Note: Cette étape nécessite que l'application Ollama soit lancée.

   		 comande bash:
   		 ollama pull phi3
    

	v. Exécution

	v.1. Ingestion des données (À faire une seule fois ou après chaque mise à jour de la connaissance) :
    		Ce script va scraper les données, les traiter et les stocker dans la base de données vectorielle.

   		comande bash:
   		 python app/ingestion.py
    

	v.2.  Lancement de l'API de support client :
    		Cela démarre le serveur web qui expose l'IA.

   		comande bash:
    		uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    
    L'API sera alors accessible à l'adresse `http://localhost:8000`.

4. Structure du Projet

- /app: Contient tout le code source de l'application (API, logique RAG, scripts d'ingestion).
- /data: Contient les données brutes extraites du site web avant traitement.
- /docs: Contient la documentation technique détaillée du projet.
- /db: Contient la base de données vectorielle ChromaDB (sera créée au premier lancement de `ingest_data.py`).