import wweb from 'whatsapp-web.js';
const { Client, LocalAuth } = wweb;
import qrcode from 'qrcode-terminal';
import { getExpertResponse } from './ai_service.js';

let botSettingsRef;

const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: { headless: 'new', args: ['--no-sandbox'] }
});

// --- NOUVELLE FONCTION EXPORTÉE ---
export function getClient() {
    return client;
}

client.on('qr', qr => {
    qrcode.generate(qr, { small: true });
});

client.on('ready', async () => {
    console.log("✅ Connexion à WhatsApp réussie ! Le bot est opérationnel.");
    
    // NOUVEAU : Traitement des messages manqués au démarrage
    console.log("[STARTUP] Recherche des messages non lus reçus hors ligne...");
    const chats = await client.getChats();
    const unreadChats = chats.filter(chat => chat.unreadCount > 0);

    if (unreadChats.length > 0) {
        console.log(`[STARTUP] ${unreadChats.length} conversation(s) non lue(s) trouvée(s). Traitement...`);
        for (const chat of unreadChats) {
            // On simule la réception d'un message pour chaque conversation non lue
            // On prend le dernier message comme déclencheur
            const messages = await chat.fetchMessages({ limit: 10 });
            const lastIncoming = messages.reverse().find(m => !m.fromMe);
            if (lastIncoming) {
                client.emit('message', lastIncoming);
            }
        }
    } else {
        console.log("[STARTUP] Aucune conversation non lue en attente.");
    }
});

function randomDelay(min = 1000, max = 3000) {
    return Math.floor(Math.random() * (max - min + 1) + min);
}

client.on('message', async message => {
    if (message.fromMe || message.type !== 'chat' || !botSettingsRef?.isActive) {
        return;
    }

    const chat = await message.getChat();
    const contact = await message.getContact();
    const contactId = message.from;
    const contactName = contact.name || contact.pushname || contactId;
    const prompt = message.body;

    console.log(`[MESSAGE REÇU] de ${contactName} (${contactId}): "${prompt}"`);

    try {
        await chat.sendStateTyping();
        // ON APPELLE MAINTENANT NOTRE NOUVELLE FONCTION
        const reply = await getExpertResponse(prompt, contactId, contactName, botSettingsRef);
        
        await new Promise(resolve => setTimeout(resolve, randomDelay()));

        await chat.clearState();
        await chat.sendMessage(reply);
        console.log(`[RÉPONSE IA EXPERTE] à ${contactName}: "${reply}"`);
    } catch (error) {
        await chat.clearState().catch(() => {});
        console.error("Erreur lors du traitement du message:", error.message);
    }
});

export function initializeWhatsApp(settings) {
    botSettingsRef = settings;
    client.initialize();
}