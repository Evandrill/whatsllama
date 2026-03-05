// whatsllama-server/src/tasks.js

import { getClient } from './whatsapp.js';
// --- CORRECTION DE L'IMPORT ---
import { getExpertResponse } from './ai_service.js'; 
import { JSONFilePreset } from 'lowdb/node';

const db = await JSONFilePreset('db.json', { conversations: {} });

let botSettingsRef;
let clientRef;
let taskIntervalId = null;

async function checkAndRelaunchInactiveChats() {
    if (!botSettingsRef?.relaunchActive) {
        return; // Pas besoin de log ici, c'est le comportement normal
    }

    console.log("[TASK] Début de la vérification des conversations inactives...");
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
            console.log(`[RELAUNCH] Le contact ${conversation.contactName} (${contactId}) est inactif. Préparation de la relance...`);
            
            try {
                // --- CORRECTION DE L'APPEL DE FONCTION ---
                const relaunchMessage = await getExpertResponse(
                    'Génère un message court et amical pour prendre des nouvelles.', // Le prompt envoyé à l'IA experte
                    contactId,
                    conversation.contactName,
                    { ...botSettingsRef, systemPrompt: botSettingsRef.relaunchPrompt }, // Les settings ne sont plus utilisés par getExpertResponse mais on les garde pour la cohérence
                    true // Indique que c'est une relance
                );

                await clientRef.sendMessage(contactId, relaunchMessage);
                console.log(`[RELAUNCH] Message de relance envoyé à ${conversation.contactName}: "${relaunchMessage}"`);
                
                await new Promise(resolve => setTimeout(resolve, 10000));
            } catch(e) {
                console.error(`[RELAUNCH] Échec de la relance pour ${contactId}:`, e.message);
            }
        }
    }
    console.log("[TASK] Vérification des conversations inactives terminée.");
}

export function restartRelaunchTask() {
    if (taskIntervalId) {
        clearInterval(taskIntervalId);
        taskIntervalId = null;
        console.log("[TASK] Ancienne tâche de relance arrêtée.");
    }

    if (botSettingsRef?.relaunchActive) {
        const intervalHours = botSettingsRef.relaunchHours || 48;
        const intervalMs = intervalHours * 3600 * 1000;
        
        console.log(`[TASK] Tâche de relance configurée. S'exécutera toutes les ${intervalHours} heure(s).`);
        taskIntervalId = setInterval(checkAndRelaunchInactiveChats, intervalMs);
    } else {
        console.log("[TASK] La relance est désactivée. Aucune tâche planifiée.");
    }
}

export function startRelaunchTask(settings) {
    botSettingsRef = settings;
    clientRef = getClient();
    restartRelaunchTask();
}