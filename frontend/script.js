// Configuration
const API_BASE_URL = 'http://localhost:8000';

// Conversation history for context
let conversationHistory = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    const userInput = document.getElementById('userInput');
    
    // Auto-resize textarea
    userInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });
    
    // Send on Enter (Shift+Enter for new line)
    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
});

// Ask predefined question
function askQuestion(question) {
    document.getElementById('userInput').value = question;
    sendMessage();
}

// Send message to backend
async function sendMessage() {
    const userInput = document.getElementById('userInput');
    const query = userInput.value.trim();
    
    if (!query) return;
    
    // Add user message to chat
    addMessage(query, 'user');
    
    // Clear input and reset height
    userInput.value = '';
    userInput.style.height = 'auto';
    
    // Disable send button
    toggleSendButton(false);
    
    // Show typing indicator
    const typingId = showTypingIndicator();
    
    try {
        // Call API
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: query,
                conversation_history: conversationHistory
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator(typingId);
        
        // Add bot response
        addMessage(data.response, 'bot', data.sources);
        
        // Update conversation history
        conversationHistory.push(
            { role: 'user', content: query },
            { role: 'assistant', content: data.response }
        );
        
        // Keep only last 6 messages (3 exchanges)
        if (conversationHistory.length > 6) {
            conversationHistory = conversationHistory.slice(-6);
        }
        
    } catch (error) {
        console.error('Error:', error);
        removeTypingIndicator(typingId);
        addMessage(
            '❌ Sorry, I encountered an error. Please check if the backend is running and try again.',
            'bot'
        );
    } finally {
        // Re-enable send button
        toggleSendButton(true);
    }
}

// Add message to chat
function addMessage(content, sender, sources = null) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = sender === 'user' ? '👤' : '🤖';
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    
    // Format message content (handle markdown-like formatting)
    const formattedContent = formatMessage(content);
    messageContent.innerHTML = formattedContent;
    
    // Add sources if available
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'message-sources';
        sourcesDiv.innerHTML = '<strong>📚 Sources:</strong><br>';
        
        sources.slice(0, 3).forEach(source => {
            const sourceTag = document.createElement('span');
            sourceTag.className = 'source-tag';
            sourceTag.textContent = `${source.category}: ${source.topic}`;
            sourcesDiv.appendChild(sourceTag);
        });
        
        messageContent.appendChild(sourcesDiv);
    }
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Format message content
function formatMessage(content) {
    // Convert markdown-like syntax to HTML
    let formatted = content
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/`(.+?)`/g, '<code>$1</code>')
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br>');
    
    // Wrap in paragraph if not already
    if (!formatted.startsWith('<p>')) {
        formatted = `<p>${formatted}</p>`;
    }
    
    return formatted;
}

// Show typing indicator
function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    const id = `typing-${Date.now()}`;
    typingDiv.id = id;
    typingDiv.className = 'message bot-message';
    
    typingDiv.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            <div class="typing-label">Thinking…</div>
            <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return id;
}

// Remove typing indicator
function removeTypingIndicator(id) {
    const typingDiv = document.getElementById(id);
    if (typingDiv) {
        typingDiv.remove();
    }
}

// Toggle send button state
function toggleSendButton(enabled) {
    const sendBtn = document.getElementById('sendBtn');
    const sendBtnText = document.getElementById('sendBtnText');
    const sendBtnLoader = document.getElementById('sendBtnLoader');
    
    sendBtn.disabled = !enabled;
    
    if (enabled) {
        sendBtnText.style.display = 'inline';
        sendBtnLoader.style.display = 'none';
    } else {
        sendBtnText.style.display = 'none';
        sendBtnLoader.style.display = 'inline-block';
    }
}

// Check backend health on load
async function checkBackendHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            console.log('✅ Backend is connected');
        }
    } catch (error) {
        console.warn('⚠️ Backend not connected. Make sure to start the backend server.');
    }
}

// Check health on load
checkBackendHealth();
