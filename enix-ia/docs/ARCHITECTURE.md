Architecture Technique de l'IA Support Client

##1. Vue d'Ensemble

L'application est conçue selon une architecture RAG (Retrieval-Augmented Generation) entièrement auto-hébergée. Cette approche a été choisie pour garantir la précision des réponses et la confidentialité des données.

Le flux de travail est le suivant :
1.  Un client pose une question via une interface (site web, système de ticket).
2.  L'interface appelle notre API (FastAPI).
3.  Notre orchestrateur RAG (LangChain) intercepte la question.
4.  Il recherche les documents les plus pertinents dans notre base de connaissances vectorielle (ChromaDB).
5.  Il envoie la question initiale et les documents pertinents au modèle de langage local (Phi-3 via Ollama).
6.  Le modèle génère une réponse en se basant uniquement sur les informations fournies.
7.  L'API renvoie la réponse au client.

## 2. Choix de l'Architecture Principale : RAG

L'approche RAG a été préférée au "fine-tuning" pour les raisons suivantes:

- Contrôle et Précision : Le modèle n'invente pas d'informations ("hallucination"). Ses réponses sont contraintes par les documents extraits de la base de connaissances d'ENIX SARL, ce qui garantit une grande fiabilité.
- Facilité de Mise à Jour : Pour mettre à jour les connaissances de l'IA (par exemple, lors de la sortie d'un nouveau produit), il suffit d'ajouter le nouveau document à la source de données et de relancer le script d'ingestion. C'est beaucoup plus simple et rapide que de ré-entraîner un modèle complet.

## 3. Composants Techniques Détaillés

- Ollama: Permet de télécharger, gérer et servir des modèles de langage open-source localement avec une simplicité maximale.

- Modèle de Langage (Microsoft Phi-3 Mini): Offre un bon compromis entre haute performance de raisonnement et faible consommation de ressources. Ce modèle est idéal pour un déploiement sur un serveur standard, tout en assurant des réponses de haute qualité.

- Base de Données Vectorielle (ChromaDB): Une base de données vectorielle légère, open-source et qui s'exécute localement. Elle est parfaite effectuer des recherches sémantiques rapides directement sur le serveur, sans dépendance externe.

- Orchestration RAG (LangChain): Ce framework fournit les briques logicielles essentielles pour construire notre pipeline RAG : chargement de documents, découpage, interaction avec le LLM et la base de données vectorielle.

- API Web (FastAPI): framework moderne pour la creation des API en python.

- Serveur d'API (Uvicorn): Le serveur ASGI standard et recommandé pour faire tourner une application FastAPI en production, garantissant performance et stabilité.

- Collecte de Données (BeautifulSoup4): Une librairie Python robuste et éprouvée pour l'extraction de données à partir de fichiers HTML. Elle nous permet de construire notre base de connaissances de manière fiable.

## 4. Flux des Données

### A. Phase d'Ingestion (Création de la base de connaissances)
1.  Scraping : Le script "cartographie.py" parcourt les URLs cibles du site d'ENIX SARL.
2.  Extraction : "extraction.py" extrait le contenu textuel de chaque page.
3.  Découpage (Chunking) : LangChain divise les textes en petits morceaux (chunks) sémantiquement cohérents.
4.  Vectorisation (Embedding) : Chaque chunk est converti en vecteur numérique par un modèle d'embedding via Ollama.
5.  Stockage : Les chunks de texte et leurs vecteurs associés sont stockés dans la base de données ChromaDB.

### B. Phase d'Inférence (Réponse à une question)
1.  Requête API : Le serveur Uvicorn/FastAPI reçoit une question.
2.  Vectorisation de la question : La question est transformée en vecteur.
3.  Recherche (Retrieval) : ChromaDB renvoie les chunks de texte dont les vecteurs sont les plus proches de celui de la question.
4.  Augmentation : Un prompt est construit, contenant la question de l'utilisateur et les chunks de texte récupérés.
5.  Génération : Le prompt est envoyé à Phi-3 via Ollama, qui génère la réponse finale.