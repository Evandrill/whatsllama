// whatsllama-server/src/server.js

import express from 'express';
import cors from 'cors';
import { restartRelaunchTask } from './tasks.js';
import { JSONFilePreset } from 'lowdb/node';

// On ouvre la connexion à la base de données ici pour la partager
const db = await JSONFilePreset('db.json', { conversations: {} });

let botSettingsRef;

const app = express();
app.use(cors());
app.use(express.json());

// Endpoint pour lire les paramètres
app.get('/settings', (req, res) => {
    res.json(botSettingsRef);
});

// Endpoint pour mettre à jour les paramètres
app.post('/settings', (req, res) => {
    Object.assign(botSettingsRef, req.body);
    console.log("[SETTINGS] Paramètres mis à jour :", botSettingsRef);
    restartRelaunchTask(); // On notifie le module des tâches de se reconfigurer
    res.json({ status: 'ok' });
});

// --- ENDPOINT /STATS AMÉLIORÉ ---
app.get('/stats', async (req, res) => {
    await db.read();
    const conversations = db.data.conversations;
    
    const totalConversations = Object.keys(conversations).length;
    let totalMessagesSent = 0;
    
    const conversationsDetail = [];

    for (const contactId in conversations) {
        const conversationData = conversations[contactId];
        const assistantMessages = conversationData.history.filter(m => m.role === 'assistant');
        const messagesSentInConv = assistantMessages.length;

        totalMessagesSent += messagesSentInConv;

        if (messagesSentInConv > 0) {
            // --- DÉBUT DE LA LOGIQUE AMÉLIORÉE ---
            let displayName = conversationData.contactName;

            // Condition : Si le nom est invalide (juste un point, ou vide), on utilise le numéro.
            if (!displayName || displayName.trim() === '.' || displayName.trim() === contactId) {
                // On extrait le numéro de l'ID (ex: "2376..." depuis "2376...@c.us")
                displayName = contactId.split('@')[0];
            }
            // --- FIN DE LA LOGIQUE AMÉLIORÉE ---

            conversationsDetail.push({
                contactName: displayName,
                messagesSent: messagesSentInConv
            });
        }
    }

    conversationsDetail.sort((a, b) => b.messagesSent - a.messagesSent);

    res.json({
        totalConversations,
        totalMessagesSent,
        conversationsDetail
    });
});
// --- FIN DE L'ENDPOINT /STATS AMÉLIORÉ ---

export function startServer(settings, port) {
    botSettingsRef = settings;
    app.listen(port, () => {
        console.log(`✅ Panneau de contrôle accessible sur http://localhost:${port}`);
    });
}