/**
 * TikTok Travel Planner - Chat Client
 * WebSocket-based chat UI with streaming support.
 */

const SESSION_ID = crypto.randomUUID();
const WS_URL = `ws://${window.location.host}/ws/${SESSION_ID}`;

// DOM Elements
const chatMessages = document.getElementById('chatMessages');
const chatContainer = document.getElementById('chatContainer');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');
const statusDot = document.querySelector('.status-dot');
const statusText = document.getElementById('statusText');

let ws = null;
let isProcessing = false;

// ============================================================
// WebSocket Connection
// ============================================================

function connect() {
    ws = new WebSocket(WS_URL);

    ws.onopen = () => {
        statusDot.classList.add('connected');
        statusDot.classList.remove('error');
        statusText.textContent = 'Đã kết nối';
        sendBtn.disabled = false;
    };

    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            handleMessage(data);
        } catch (e) {
            console.error('Parse error:', e);
        }
    };

    ws.onclose = () => {
        statusDot.classList.remove('connected');
        statusDot.classList.add('error');
        statusText.textContent = 'Mất kết nối';
        sendBtn.disabled = true;

        // Reconnect after 3 seconds
        setTimeout(connect, 3000);
    };

    ws.onerror = () => {
        statusDot.classList.remove('connected');
        statusDot.classList.add('error');
        statusText.textContent = 'Lỗi kết nối';
    };
}

// ============================================================
// Message Handling
// ============================================================

function handleMessage(data) {
    switch (data.type) {
        case 'assistant':
            removeTypingIndicator();
            appendMessage('assistant', data.content);
            break;

        case 'tool_call':
            appendMessage('tool-call', data.content);
            break;

        case 'tool_result':
            appendMessage('tool-result', data.content);
            break;

        case 'status':
            showTypingIndicator();
            break;

        case 'error':
            removeTypingIndicator();
            appendMessage('error', data.content);
            break;

        case 'done':
            removeTypingIndicator();
            isProcessing = false;
            sendBtn.disabled = false;
            messageInput.disabled = false;
            messageInput.focus();
            break;
    }
}

function appendMessage(type, content) {
    const msgEl = document.createElement('div');
    msgEl.className = `message ${type}`;

    const avatar = document.createElement('div');
    avatar.className = 'msg-avatar';

    if (type === 'user') {
        avatar.textContent = '👤';
    } else if (type === 'assistant') {
        avatar.textContent = '🤖';
    }

    const contentEl = document.createElement('div');
    contentEl.className = 'msg-content';
    contentEl.innerHTML = formatMarkdown(content);

    if (type === 'user' || type === 'assistant') {
        msgEl.appendChild(avatar);
    }
    msgEl.appendChild(contentEl);

    chatMessages.appendChild(msgEl);
    scrollToBottom();
}

function showTypingIndicator() {
    if (document.getElementById('typingIndicator')) return;

    const el = document.createElement('div');
    el.id = 'typingIndicator';
    el.className = 'message assistant';
    el.innerHTML = `
        <div class="msg-avatar">🤖</div>
        <div class="msg-content">
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    chatMessages.appendChild(el);
    scrollToBottom();
}

function removeTypingIndicator() {
    const el = document.getElementById('typingIndicator');
    if (el) el.remove();
}

function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// ============================================================
// Markdown Formatting (simple)
// ============================================================

function formatMarkdown(text) {
    if (!text) return '';

    return text
        // Bold
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        // Italic
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        // Code
        .replace(/`(.*?)`/g, '<code>$1</code>')
        // Links
        .replace(
            /(https?:\/\/[^\s<]+)/g,
            '<a href="$1" target="_blank" rel="noopener">$1</a>'
        )
        // Unordered lists
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
        // Newlines
        .replace(/\n/g, '<br>');
}

// ============================================================
// User Input
// ============================================================

function sendMessage() {
    const text = messageInput.value.trim();
    if (!text || isProcessing || !ws || ws.readyState !== WebSocket.OPEN) return;

    // Show user message
    appendMessage('user', text);

    // Send to server
    ws.send(JSON.stringify({ content: text }));

    // Reset input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    isProcessing = true;
    sendBtn.disabled = true;
    messageInput.disabled = true;
}

// Auto-resize textarea
messageInput.addEventListener('input', () => {
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
    sendBtn.disabled = !messageInput.value.trim();
});

// Send on Enter (Shift+Enter for newline)
messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Send button click
sendBtn.addEventListener('click', sendMessage);

// Clear chat
clearBtn.addEventListener('click', () => {
    chatMessages.innerHTML = '';
    // Reconnect with new session for fresh state
    if (ws) ws.close();
    window.location.reload();
});

// ============================================================
// Initialize
// ============================================================

connect();
