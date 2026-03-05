# WhatsLLaMA - Serveur Autonome

Ce projet constitue le cœur du système WhatsLLaMA. Il s'agit d'un serveur Node.js utilisant `whatsapp-web.js` pour se connecter à WhatsApp Web et fournir des réponses automatiques générées par une IA locale via Ollama. 

Il est contrôlé par une extension Chrome compagnon (`whatsllama-extension`) qui sert de panneau de configuration.

## Architecture

Le système repose sur une architecture client-serveur robuste :

- **Serveur Node.js (ce projet)** : Le cerveau du système, gérant l'ensemble de la logique :
  - Connexion persistante à WhatsApp.
  - Écoute des messages en temps réel.
  - Gestion de l'historique des conversations dans une base de données fichier (`db.json`).
  - Communication avec l'API locale d'Ollama.
  - Tâches planifiées (ex. : relance proactive).
  - Exposition d'une API HTTP pour le contrôle externe.

- **Extension Chrome** : Le panneau de contrôle, offrant une interface utilisateur pour lire et modifier la configuration du serveur via son API.

## Prérequis

1. **Node.js** : Version LTS (ex. : v20.x) ou supérieure.
2. **Ollama** : Une instance d'Ollama doit être en cours d'exécution avec un modèle téléchargé (ex. : `ollama pull mistral`).

## Installation

1. Clonez ce dépôt.
2. Naviguez dans le dossier `whatsllama-server`.
3. Installez les dépendances :

   ```bash
   npm install
   ```

## Lancement

Pour que le système fonctionne, trois composants doivent être actifs :

1. **Lancer Ollama** :
   Dans un terminal, exécutez la commande suivante pour autoriser les requêtes externes :

   ```bash
   OLLAMA_ORIGINS=* ollama serve
   ```

2. **Lancer le Serveur WhatsLLaMA** :
   Dans un second terminal, naviguez dans le dossier `whatsllama-server` et exécutez :

   ```bash
   node app.js
   ```

   - **Première exécution** : Un QR code s'affichera dans le terminal. Scannez-le avec votre téléphone via WhatsApp (`Paramètres > Appareils connectés`).
   - **Exécutions suivantes** : La session sera chargée automatiquement depuis le dossier `.wwebjs_auth/`.

3. **Lancer l'Extension Chrome** :
   - Chargez le dossier `whatsllama-extension` en mode développeur dans Chrome.
   - Ouvrez WhatsApp Web dans un onglet.
   - Utilisez le popup de l'extension pour configurer le bot.

## API du Serveur

Le serveur expose une API simple sur `http://localhost:3000` :

- `GET /settings` : Renvoie la configuration actuelle du bot.
- `POST /settings` : Met à jour la configuration du bot. Le corps de la requête doit être un objet JSON avec les paramètres à modifier.
- `GET /stats` : Renvoie les statistiques d'utilisation (nombre de conversations et de messages).

## Structure des Fichiers

- `app.js` : Point d'entrée principal initialisant tous les modules.
- `db.js` : Gère la base de données fichier (`db.json`) avec `lowdb`.
- `/src` : Contient les modules logiques principaux :
  - `whatsapp.js` : Gère la logique du client `whatsapp-web.js`.
  - `ollama.js` : Gère la communication avec l'API d'Ollama.
  - `server.js` : Gère le serveur Express et les endpoints de l'API.
  - `tasks.js` : Gère les tâches planifiées (relance proactive).