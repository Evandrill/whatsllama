# WhatsLLaMA - Serveur Orchestrateur

Ce projet est le composant central du système WhatsLLaMA. C'est un serveur Node.js qui agit comme un **orchestrateur** entre WhatsApp et un service d'IA externe.

## Architecture Globale

Le système repose sur une architecture à trois composants :

1. **Serveur IA Python (`enix-ia`) - Le Cerveau :**
   - Implémente la logique RAG (Retrieval-Augmented Generation).
   - Se connecte à Ollama et à une base de connaissances vectorielle.
   - Expose une API (`/query`) pour la génération de réponses.

2. **Serveur Orchestrateur (`whatsllama-server`) - Le Cœur (ce projet) :**
   - Se connecte à WhatsApp Web via `whatsapp-web.js`.
   - Écoute les messages entrants et gère l'historique dans une base `db.json`.
   - Appelle l'API du Cerveau IA pour obtenir les réponses.
   - Gère les tâches annexes (relance, "typing...").
   - Expose une API (`/settings`, `/stats`) pour le Panneau de Contrôle.

3. **Extension Chrome (`whatsllama-extension`) - Le Panneau de Contrôle :**
   - Fournit une interface utilisateur pour configurer et superviser l'Orchestrateur.

## Prérequis

- **Node.js :** Version LTS (v20.x ou supérieure).
- **Python :** Version 3.9 ou supérieure, avec les dépendances du projet `enix-ia` installées.
- **Ollama :** Doit être en cours d'exécution.

## Installation

1. Clonez ce dépôt.
2. Naviguez dans le dossier `whatsllama-server`.
3. Installez les dépendances :
   ```bash
   npm install
   ```

## Procédure de Lancement Complète

Pour que le système fonctionne, les trois serveurs doivent être lancés dans l'ordre suivant :

1. **Terminal 1 - Ollama :**
   ```bash
   OLLAMA_ORIGINS=* ollama serve
   ```

2. **Terminal 2 - Cerveau IA Python :**
   - Naviguez vers le dossier `enix-ia`.
   - Lancez le serveur FastAPI :
     ```bash
     uvicorn app.main:app --reload
     ```

3. **Terminal 3 - Orchestrateur WhatsApp (ce projet) :**
   - Naviguez vers le dossier `whatsllama-server`.
   - Lancez le serveur :
     ```bash
     node app.js
     ```
   - **À la première exécution :** Scannez le QR code affiché dans le terminal avec votre téléphone WhatsApp. La session sera ensuite sauvegardée.

4. **Navigateur Chrome :**
   - Chargez l'extension `whatsllama-extension` en mode développeur.
   - Ouvrez WhatsApp Web.
   - Utilisez le popup de l'extension pour contrôler le bot.

## Structure du Projet

- `app.js` : Point d'entrée qui initialise tous les modules.
- `db.js` : Gère la base de données `db.json` avec `lowdb`.
- `/src` : Contient les modules logiques :
  - `whatsapp.js` : Gère le client `whatsapp carton
  - `ai_service.js` : Gère la communication avec l'API du Cerveau IA Python.
  - `server.js` : Gère le serveur Express et l'API de contrôle.
  - `tasks.js` : Gère les tâches planifiées.