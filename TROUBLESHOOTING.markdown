# Guide de Dépannage - WhatsLLaMA

Ce document couvre les problèmes les plus courants pour l'ensemble de l'écosystème WhatsLLaMA.

## Erreur : Le popup de l'extension affiche "Erreur : Serveur hors ligne"

- **Symptôme :** L'interface de l'extension est grisée.
- **Cause :** Le serveur Node.js (`whatsllama-server`) n'est pas en cours d'exécution ou n'est pas accessible.
- **Solution :**
  1. Vérifiez que le terminal exécutant `node app.js` est bien actif et ne montre pas d'erreurs.
  2. Assurez-vous que le message `✅ Panneau de contrôle accessible sur http://localhost:3000` est bien visible.
  3. Vérifiez qu'aucun pare-feu ne bloque les connexions sur le port 3000.

## Erreur : Le bot ne répond pas, le log du serveur Node.js affiche "L'appel à l'IA experte a échoué"

- **Symptôme :** Le bot reçoit les messages mais ne répond pas. La console affiche une erreur de communication.
- **Cause :** Le serveur Node.js n'arrive pas à communiquer avec le serveur Python (`enix-ia`).
- **Solution :**
  1. Vérifiez que le terminal exécutant `uvicorn app.main:app` est bien actif et ne montre pas d'erreurs.
  2. Assurez-vous que le serveur Python écoute bien sur le port 8000.
  3. Testez l'API Python directement en allant sur `http://localhost:8000/docs` dans votre navigateur.

## Erreur : Le serveur Python affiche "Erreur : L'appel à Ollama a échoué"

- **Symptôme :** Le bot reçoit les messages, la requête arrive au serveur Python, mais il y a une erreur.
- **Cause :** Le serveur Python n'arrive pas à communiquer avec l'API d'Ollama.
- **Solution :**
  1. Vérifiez que le terminal exécutant `ollama serve` est bien actif.
  2. Assurez-vous d'avoir lancé Ollama avec la commande `OLLAMA_ORIGINS=* ollama serve`.
  3. Vérifiez que le nom du modèle utilisé dans le code Python (`MODEL_NAME`) correspond à un modèle que vous avez bien téléchargé (`ollama list`).

## Problème : Le QR code ne s'affiche pas ou le serveur Node.js plante au démarrage

- **Symptôme :** Le script `node app.js` s'arrête prématurément.
- **Cause :** C'est souvent un problème avec Puppeteer (le navigateur headless utilisé par `whatsapp-web.js`).
- **Solution :**
  1. Essayez de supprimer le dossier `.wwebjs_auth/` et le dossier `puppeteer/` dans `node_modules/` pour forcer une réinstallation propre (`npm install`).
  2. Sur Linux, des dépendances supplémentaires peuvent être nécessaires. Consultez la documentation de `puppeteer`.

## Problème : Le bot ne répond pas aux messages envoyés quand il était hors ligne

- **Symptôme :** Le bot ne traite que les messages reçus pendant qu'il est actif.
- **Cause :** La logique de rattrapage au démarrage a peut-être échoué.
- **Solution :**
  1. Vérifiez la console du serveur Node.js au démarrage. Vous devriez voir les logs `[STARTUP] Recherche des messages non lus...`.
  2. Assurez-vous que votre session est bien authentifiée. Si la connexion échoue, cette logique ne peut pas s'exécuter.