// Fichier : static/script.js (Version 6.9 - Interface Finale)

document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');
    const header = document.getElementById('chat-header');
    
    // MODIFICATION : On récupère l'indicateur qui existe déjà dans le HTML
    const typingIndicator = document.getElementById('typing-indicator');

    header.querySelector('span').textContent = '(Architecture v6.9 - Finale)';
    let chatHistory = [];

    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const userMessage = chatInput.value.trim();
        if (!userMessage) return;

        addMessage(userMessage, 'user');
        chatInput.value = '';

        // ÉTAPE 1 : L'indicateur apparaît
        typingIndicator.classList.remove('hidden');
        typingIndicator.scrollIntoView({ behavior: "smooth" });

        try {
            const response = await fetch('/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    question: userMessage,
                    chat_history: chatHistory
                })
            });

            if (!response.ok) throw new Error('Erreur réseau.');

            const data = await response.json();

            chatHistory = data.chat_history;
            addMessage(data.answer, 'ai');

        } catch (error) {
            addMessage("Désolée, une erreur de communication est survenue.", 'ai');
            console.error(error);
        } finally {
            // ÉTAPE 2 : L'indicateur disparaît, que la réponse soit un succès ou une erreur
            typingIndicator.classList.add('hidden');
        }
    });

    function addMessage(text, sender) {
        const messageElement = document.createElement('div');
        messageElement.className = `message ${sender}`;
        messageElement.innerText = text;
        chatMessages.appendChild(messageElement);
        messageElement.scrollIntoView({ behavior: "smooth" });
    }
});