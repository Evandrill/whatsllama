// whatsllama-server/src/server.js

import express from 'express';
import cors from 'cors';
import { restartRelaunchTask } from './tasks.js';
import { getQrCode } from './whatsapp.js';
import { JSONFilePreset } from 'lowdb/node';
import { SettingsSchema } from './schemas.js';
import logger from './logger.js';
import axios from 'axios';

// On ouvre la connexion à la base de données ici pour la partager
const db = await JSONFilePreset('db.json', { conversations: {} });

let botSettingsRef;

const app = express();
app.use(cors());
app.use(express.json());

// Middleware de health check pour l'IA
app.get('/health/ai', async (req, res) => {
    try {
        const response = await axios.get(process.env.AI_HEALTH_URL || 'http://localhost:8000/health', { timeout: 2000 });
        res.json({ status: 'ok', ai: response.data });
    } catch (error) {
        res.status(503).json({ status: 'error', message: 'AI service unavailable' });
    }
});

// Endpoint pour lire les paramètres
app.get('/settings', (req, res) => {
    res.json(botSettingsRef);
});

// Endpoint pour obtenir le QR Code
app.get('/qr', (req, res) => {
    const qr = getQrCode();
    if (qr) {
        res.json({ qr });
    } else {
        res.status(404).json({ message: 'QR Code not available' });
    }
});

// Endpoint pour mettre à jour les paramètres
app.post('/settings', (req, res) => {
    const result = SettingsSchema.safeParse(req.body);

    if (!result.success) {
        logger.warn('Tentative de mise à jour des paramètres avec des données invalides', result.error.format());
        return res.status(400).json({ status: 'error', errors: result.error.format() });
    }

    Object.assign(botSettingsRef, result.data);
    logger.info("Paramètres mis à jour", { settings: botSettingsRef });
    restartRelaunchTask();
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
        logger.info(`Panneau de contrôle accessible sur http://localhost:${port}`);
    });
}