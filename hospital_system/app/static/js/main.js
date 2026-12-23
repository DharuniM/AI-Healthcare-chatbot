document.addEventListener('DOMContentLoaded', () => {
    // Chatbot Toggle Logic
    const chatToggle = document.getElementById('chat-toggle');
    const chatWidget = document.getElementById('chatbot-widget');
    const closeChat = document.getElementById('close-chat');

    if (chatToggle && chatWidget) {
        chatToggle.addEventListener('click', () => {
            chatWidget.classList.add('active');
            chatToggle.classList.add('hidden');
        });

        closeChat.addEventListener('click', () => {
            chatWidget.classList.remove('active');
            chatToggle.classList.remove('hidden');
        });

        // Chatbot Logic
        const chatForm = document.getElementById('chat-form');
        const chatInput = document.getElementById('chat-input');
        const chatBody = document.getElementById('chat-body');

        const appendMessage = (text, sender) => {
            const msgDiv = document.createElement('div');
            msgDiv.classList.add('msg', sender === 'user' ? 'user-msg' : 'bot-msg');
            if (sender === 'user') {
                msgDiv.textContent = text;
            } else {
                msgDiv.innerHTML = text; // server escapes this
            }
            chatBody.appendChild(msgDiv);
            chatBody.scrollTop = chatBody.scrollHeight;
        };

        if(chatForm) {
            chatForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const text = chatInput.value.trim();
                if(!text) return;

                appendMessage(text, 'user');
                chatInput.value = '';

                try {
                    const response = await fetch('/api/chatbot', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message: text })
                    });
                    
                    const data = await response.json();
                    if(response.ok) {
                        appendMessage(data.reply, 'bot');
                    } else {
                        appendMessage("Error communicating with servers.", 'bot');
                    }
                } catch (err) {
                    appendMessage("Network error. Try again.", 'bot');
                }
            });
        }
    }

    // Theme Toggle Logic
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        // Set initial icon based on current state
        if (document.documentElement.classList.contains('dark-mode')) {
            themeToggle.textContent = '☀️';
        } else {
            themeToggle.textContent = '🌙';
        }

        themeToggle.addEventListener('click', () => {
            const isDark = document.documentElement.classList.toggle('dark-mode');
            localStorage.setItem('theme', isDark ? 'dark' : 'light');
            themeToggle.textContent = isDark ? '☀️' : '🌙';
        });
    }
});
