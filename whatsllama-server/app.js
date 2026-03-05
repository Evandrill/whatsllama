import 'dotenv/config';
import { initializeWhatsApp, getClient } from './src/whatsapp.js';
import { startServer } from './src/server.js';
import { startRelaunchTask } from './src/tasks.js';
import logger from './src/logger.js';

logger.info("Démarrage du serveur WhatsLLaMA v3.0 (Enhanced)...");

let botSettings = {
  isActive: process.env.DEFAULT_ACTIVE === 'true',
  modelName: process.env.DEFAULT_MODEL || 'mistral',
  systemPrompt: process.env.DEFAULT_SYSTEM_PROMPT || 'Tu es un assistant personnel.',
  relaunchActive: process.env.RELAUNCH_ACTIVE === 'true',
  relaunchHours: parseFloat(process.env.RELAUNCH_HOURS || '48'),
  relaunchPrompt: process.env.RELAUNCH_PROMPT || ''
};

const SERVER_PORT = process.env.PORT || 3000;

startServer(botSettings, SERVER_PORT);
initializeWhatsApp(botSettings);

// On attend que le client soit prêt avant de démarrer les tâches qui en dépendent
const client = getClient();
client.on('ready', () => {
    startRelaunchTask(botSettings);
});