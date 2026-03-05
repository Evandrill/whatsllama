import { JSONFilePreset } from 'lowdb/node';

const defaultData = { conversations: {} };
const db = await JSONFilePreset('db.json', defaultData);

const MAX_HISTORY_LENGTH = 20;

export function getHistory(contactId) {
    return db.data.conversations[contactId]?.history || [];
}

export async function addMessage(contactId, contactName, message) {
    if (!db.data.conversations[contactId]) {
        db.data.conversations[contactId] = { contactName: contactName, history: [] };
    }
    // Met à jour le nom au cas où il aurait changé
    db.data.conversations[contactId].contactName = contactName;
    
    const history = db.data.conversations[contactId].history;
    history.push(message);

    while (history.length > MAX_HISTORY_LENGTH) {
        history.shift();
    }
    
    await db.write();
}