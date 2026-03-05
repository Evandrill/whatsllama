// whatsllama-server/src/ai_service.js
import axios from 'axios';
import { getHistory, addMessage } from '../db.js';
import logger from './logger.js';

const AI_API_URL = process.env.AI_API_URL || 'http://localhost:8000/query';

export async function getExpertResponse(prompt, contactId, contactName, settings, isRelaunch = false) {
    // Si ce n'est pas une relance, on sauvegarde le message de l'utilisateur
    if (!isRelaunch) {
        await addMessage(contactId, contactName, { role: 'user', content: prompt, timestamp: Date.now() });
    }
    
    const historyObjects = getHistory(contactId);
    
    // On prépare le payload pour l'API Python
    const payload = {
        question: prompt,
        chat_history: historyObjects
    };
    
    // Si c'est une relance, on envoie un historique vide
    // car la logique de relance est autonome.
    if (isRelaunch) {
        payload.chat_history = [];
    }

    try {
        logger.info(`Envoi de la requête à l'API Python pour ${contactName}`);
        const response = await axios.post(AI_API_URL, payload);
        const replyText = response.data.answer;
        
        if (!replyText) {
            throw new Error("L'API de l'IA experte a retourné une réponse vide.");
        }

        // On sauvegarde TOUJOURS la réponse de l'IA
        await addMessage(contactId, contactName, { role: 'assistant', content: replyText, timestamp: Date.now() });
        
        return replyText;
    } catch (error) {
        logger.error("Erreur de communication avec l'API Python", {
            error: error.response?.data || error.message,
            contactName
        });
        throw new Error("L'appel à l'IA experte a échoué.");
    }
}