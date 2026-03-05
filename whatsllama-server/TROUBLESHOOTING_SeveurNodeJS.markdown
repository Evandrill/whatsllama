# Guide de Dépannage - WhatsLLaMA Serveur

Ce document recense les problèmes courants rencontrés avec le serveur WhatsLLaMA et leurs solutions.

## 1. Le serveur ne démarre pas ou plante immédiatement

- **Symptôme** : Erreurs liées à `require` ou `import`.
- **Cause** : Absence de la propriété `"type": "module"` dans le fichier `package.json`.
- **Solution** : Vérifiez que votre `package.json` contient la ligne `"type": "module"` à la racine de l'objet.

## 2. Le QR code n'apparaît pas, le programme se bloque

- **Symptôme** : Le script s'arrête après le message `Initialisation du client WhatsApp...` sans afficher de QR code ni d'erreur.
- **Cause** : Problème avec Puppeteer (navigateur headless), souvent dû à des dépendances manquantes, notamment sur Linux.
- **Solution** :
  1. Arrêtez le serveur avec `Ctrl+C`.
  2. Supprimez le dossier `.wwebjs_auth/` pour forcer une nouvelle session.
  3. Sur Linux, installez les dépendances supplémentaires requises par `puppeteer` (consultez la documentation officielle pour votre distribution).
  4. Assurez-vous que l'option `headless: 'new'` est correctement configurée dans `src/whatsapp.js`.

## 3. Le bot répond "Désolé, problème technique"

- **Symptôme** : Le bot reçoit les messages mais répond systématiquement par un message d'erreur.
- **Cause** : Échec de la communication avec l'API d'Ollama.
- **Solution** :
  1. Vérifiez que l'instance d'Ollama est en cours d'exécution.
  2. Assurez-vous d'avoir lancé Ollama avec la commande `OLLAMA_ORIGINS=* ollama serve` pour autoriser les requêtes externes.
  3. Confirmez que le nom du modèle (`OLLAMA_MODEL`) dans `app.js` correspond à un modèle téléchargé (vérifiez avec `ollama list`).

## 4. Le popup de l'extension affiche "Erreur : Serveur hors ligne"

- **Symptôme** : L'interface de l'extension est grisée et signale une erreur de connexion.
- **Cause** : Le serveur Node.js (`app.js`) n'est pas en cours d'exécution ou est inaccessible.
- **Solution** :
  1. Vérifiez que le terminal exécutant `whatsllama-server` est actif et n'affiche pas d'erreurs.
  2. Assurez-vous que le serveur écoute sur le port 3000 (le message `✅ Panneau de contrôle accessible...` doit apparaître).
  3. Vérifiez qu'aucun pare-feu ne bloque les connexions sur le port 3000.

## 5. La relance automatique ne se déclenche pas

- **Symptôme** : Le bot répond correctement mais n'envoie jamais de messages de relance.
- **Cause 1** : La fonctionnalité de relance est désactivée.
  - **Solution** : Vérifiez dans le popup de l'extension que l'option "Activer la relance" est activée.
- **Cause 2** : Les conditions de relance ne sont pas remplies.
  - **Solution** : La relance automatique ne se déclenche que si le **dernier message** d'une conversation provient de **l'assistant** (`role: 'assistant'`) et que le délai défini est dépassé. Si le dernier message provient de l'utilisateur, aucune relance ne sera effectuée (comportement attendu).