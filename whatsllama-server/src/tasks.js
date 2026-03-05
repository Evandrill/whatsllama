// whatsllama-server/src/tasks.js

import { getClient } from './whatsapp.js';
import { getExpertResponse } from './ai_service.js'; 
import { JSONFilePreset } from 'lowdb/node';
import logger from './logger.js';

const db = await JSONFilePreset('db.json', { conversations: {} });

let botSettingsRef;
let clientRef;
let taskIntervalId = null;

async function checkAndRelaunchInactiveChats() {
    if (!botSettingsRef?.relaunchActive) {
        return;
    }

    logger.info("Début de la vérification des conversations inactives...");
    await db.read();
    const allConversations = db.data.conversations;
    const now = Date.now();
    const inactivityThreshold = (botSettingsRef.relaunchHours || 48) * 3600 * 1000;

    for (const contactId in allConversations) {
        if (contactId.endsWith('@g.us')) continue;

        const conversation = allConversations[contactId];
        if (conversation.history.length === 0) continue;

        const lastMessage = conversation.history[conversation.history.length - 1];
        if (lastMessage.role !== 'assistant') continue;

        const timeSinceLastMessage = now - lastMessage.timestamp;

        if (timeSinceLastMessage > inactivityThreshold) {
            logger.info(`Le contact ${conversation.contactName} (${contactId}) est inactif. Préparation de la relance...`);
            
            try {
                const relaunchMessage = await getExpertResponse(
                    'Génère un message court et amical pour prendre des nouvelles.',
                    contactId,
                    conversation.contactName,
                    { ...botSettingsRef, systemPrompt: botSettingsRef.relaunchPrompt },
                    true
                );

                await clientRef.sendMessage(contactId, relaunchMessage);
                logger.info(`Message de relance envoyé à ${conversation.contactName}`, { message: relaunchMessage });
                
                await new Promise(resolve => setTimeout(resolve, 10000));
            } catch(e) {
                logger.error(`Échec de la relance pour ${contactId}`, { error: e.message });
            }
        }
    }
    logger.info("Vérification des conversations inactives terminée.");
}

export function restartRelaunchTask() {
    if (taskIntervalId) {
        clearInterval(taskIntervalId);
        taskIntervalId = null;
        logger.info("Ancienne tâche de relance arrêtée.");
    }

    if (botSettingsRef?.relaunchActive) {
        const intervalHours = botSettingsRef.relaunchHours || 48;
        const intervalMs = intervalHours * 3600 * 1000;
        
        logger.info(`Tâche de relance configurée. S'exécutera toutes les ${intervalHours} heure(s).`);
        taskIntervalId = setInterval(checkAndRelaunchInactiveChats, intervalMs);
    } else {
        logger.info("La relance est désactivée. Aucune tâche planifiée.");
    }
}

export function startRelaunchTask(settings) {
    botSettingsRef = settings;
    clientRef = getClient();
    restartRelaunchTask();
}