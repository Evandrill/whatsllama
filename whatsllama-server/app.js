import { initializeWhatsApp, getClient } from './src/whatsapp.js';
import { startServer } from './src/server.js';
import { startRelaunchTask } from './src/tasks.js';

console.log("Démarrage du serveur WhatsLLaMA v2.6 (Proactive)...");

let botSettings = {
  isActive: true,
  modelName: 'mistral',
  systemPrompt: 'Tu es un assistant personnel. Réponds en une seule phrase courte et directe.',
  // --- NOUVEAUX PARAMÈTRES ---
  relaunchActive: true, // Mettez 'true' ici pour tester
  relaunchHours: 0.02,
  relaunchPrompt: 'Tu es un ami qui prend des nouvelles. Écris un court message amical (moins de 10 mots) pour relancer la conversation.'
};

const SERVER_PORT = 3000;

startServer(botSettings, SERVER_PORT);
initializeWhatsApp(botSettings);

// On attend que le client soit prêt avant de démarrer les tâches qui en dépendent
const client = getClient();
client.on('ready', () => {
    startRelaunchTask(botSettings);
});