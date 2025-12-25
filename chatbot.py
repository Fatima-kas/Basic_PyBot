"""
SIMPLE CHATBOT - ChatGPT Style Interface
Save as: chatbot_web.py
Run: python chatbot_web.py
Then open: http://localhost:5002
"""

from flask import Flask, render_template_string, request, jsonify
import random
from datetime import datetime

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PyBot - AI Chatbot</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" href="/static/chatbot.css">
</head>
<body>
    <div class="chat-container">
        <div class="sidebar">
            <div class="sidebar-header">
                <h2><i class="fas fa-robot"></i> PyBot</h2>
            </div>
            <button class="new-chat-btn" onclick="clearChat()">
                <i class="fas fa-plus"></i> New Chat
            </button>
            <div class="sidebar-footer">
                <p><i class="fas fa-info-circle"></i> Simple AI Assistant</p>
            </div>
        </div>

        <div class="main-content">
            <div class="chat-messages" id="chatMessages">
                <div class="welcome-message">
                    <div class="bot-icon">
                        <i class="fas fa-robot"></i>
                    </div>
                    <h1>Hello! I'm PyBot</h1>
                    <p>I'm here to help you. Ask me anything!</p>
                </div>
            </div>

            <div class="input-area">
                <div class="input-wrapper">
                    <textarea 
                        id="userInput" 
                        placeholder="Send a message..." 
                        rows="1"
                        onkeypress="handleKeyPress(event)"></textarea>
                    <button class="send-btn" onclick="sendMessage()">
                        <i class="fas fa-paper-plane"></i>
                    </button>
                </div>
            </div>
        </div>
    </div>

    <script>
        function getCurrentTime() {
            return new Date().toLocaleTimeString('en-US', { 
                hour: 'numeric', 
                minute: '2-digit' 
            });
        }

        function scrollToBottom() {
            const messages = document.getElementById('chatMessages');
            messages.scrollTop = messages.scrollHeight;
        }

        function addMessage(text, isUser) {
            const messages = document.getElementById('chatMessages');
            
            // Remove welcome message if exists
            const welcome = messages.querySelector('.welcome-message');
            if (welcome) {
                welcome.remove();
            }

            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
            
            if (!isUser) {
                messageDiv.innerHTML = `
                    <div class="message-icon">
                        <i class="fas fa-robot"></i>
                    </div>
                    <div class="message-content">
                        <div class="message-text">${text}</div>
                    </div>
                `;
            } else {
                messageDiv.innerHTML = `
                    <div class="message-content">
                        <div class="message-text">${text}</div>
                    </div>
                    <div class="message-icon user-icon">
                        <i class="fas fa-user"></i>
                    </div>
                `;
            }
            
            messages.appendChild(messageDiv);
            scrollToBottom();
        }

        function showTyping() {
            const messages = document.getElementById('chatMessages');
            const typing = document.createElement('div');
            typing.className = 'message bot-message typing-message';
            typing.id = 'typing';
            typing.innerHTML = `
                <div class="message-icon">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <div class="typing-indicator">
                        <span></span><span></span><span></span>
                    </div>
                </div>
            `;
            messages.appendChild(typing);
            scrollToBottom();
        }

        function hideTyping() {
            const typing = document.getElementById('typing');
            if (typing) typing.remove();
        }

        async function sendMessage() {
            const input = document.getElementById('userInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            addMessage(message, true);
            input.value = '';
            input.style.height = 'auto';
            
            showTyping();
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message: message})
                });
                
                const data = await response.json();
                
                setTimeout(() => {
                    hideTyping();
                    addMessage(data.response, false);
                }, 800);
                
            } catch (error) {
                hideTyping();
                addMessage('Sorry, something went wrong. Please try again.', false);
            }
        }

        function handleKeyPress(event) {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
            }
        }

        function clearChat() {
            const messages = document.getElementById('chatMessages');
            messages.innerHTML = `
                <div class="welcome-message">
                    <div class="bot-icon">
                        <i class="fas fa-robot"></i>
                    </div>
                    <h1>Hello! I'm PyBot</h1>
                    <p>I'm here to help you. Ask me anything!</p>
                </div>
            `;
        }

        // Auto-resize textarea
        const textarea = document.getElementById('userInput');
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 200) + 'px';
        });

        // Focus input on load
        window.onload = function() {
            document.getElementById('userInput').focus();
        };
    </script>
</body>
</html>
"""

RESPONSES = {
    'greetings': {
        'patterns': ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening'],
        'replies': [
            "Hello! How can I help you today?",
            "Hi there! What brings you here?",
            "Hey! Great to see you! How are you doing?",
            "Greetings! I'm here to chat with you!"
        ]
    },
    'how_are_you': {
        'patterns': ['how are you', 'how are you doing', 'how do you do', 'whats up', "what's up", "how's it going"],
        'replies': [
            "I'm doing great, thanks for asking! How about you?",
            "I'm functioning perfectly! How are you feeling today?",
            "All systems operational! What about you?",
            "I'm excellent! Thanks for checking in!"
        ]
    },
    'name_query': {
        'patterns': ['what is your name', 'whats your name', 'who are you', 'your name'],
        'replies': [
            "I'm PyBot, your friendly AI assistant!",
            "My name is PyBot. Nice to meet you!",
            "I go by PyBot. What's your name?"
        ]
    },
    'help': {
        'patterns': ['help', 'what can you do', 'help me', 'assist', 'commands'],
        'replies': [
            "I can chat with you about various topics! Try asking me about:\n• How I'm doing\n• My name\n• The time or date\n• Tell me a joke\n• Or just have a conversation!"
        ]
    },
    'time': {
        'patterns': ['time', 'what time', 'current time', 'clock'],
        'replies': [
            f"The current time is {datetime.now().strftime('%I:%M %p')}"
        ]
    },
    'date': {
        'patterns': ['date', 'what date', 'today', 'current date', "what day"],
        'replies': [
            f"Today's date is {datetime.now().strftime('%B %d, %Y')}",
            f"It's {datetime.now().strftime('%A, %B %d, %Y')}!"
        ]
    },
    'joke': {
        'patterns': ['joke', 'tell me a joke', 'make me laugh', 'funny', 'humor'],
        'replies': [
            "Why do programmers prefer dark mode?\nBecause light attracts bugs!",
            "What's a computer's favorite snack?\nMicrochips!",
            "Why did the Python programmer get cold?\nBecause they forgot to close the Windows!",
            "How many programmers does it take to change a light bulb?\nNone, that's a hardware problem!",
            "Why do Java developers wear glasses?\nBecause they can't C#!"
        ]
    },
    'thanks': {
        'patterns': ['thank you', 'thanks', 'thank', 'appreciate', 'thx'],
        'replies': [
            "You're very welcome!",
            "Happy to help!",
            "No problem at all!",
            "Anytime! That's what I'm here for!"
        ]
    },
    'goodbye': {
        'patterns': ['bye', 'goodbye', 'see you', 'exit', 'quit', 'later', 'farewell'],
        'replies': [
            "Goodbye! Have a wonderful day!",
            "See you later! Take care!",
            "Bye! Come back anytime!",
            "Farewell! It was nice chatting with you!"
        ]
    }
}

def get_response(user_input):
    user_input_lower = user_input.lower().strip()
    
    for category, data in RESPONSES.items():
        for pattern in data['patterns']:
            if pattern in user_input_lower:
                return random.choice(data['replies'])
    
    default_responses = [
        "I'm not sure I understand. Can you rephrase that?",
        "Hmm, I don't quite get it. Try asking something else!",
        "That's interesting! But I'm not programmed to respond to that yet.",
        "I'm still learning! Type 'help' to see what I can do!"
    ]
    return random.choice(default_responses)

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')
    response = get_response(user_message)
    return jsonify({'response': response})

@app.route('/static/chatbot.css')
def style():
    css = """
/* ChatGPT-Style Chatbot CSS */

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', sans-serif;
    background: #f7f7f8;
    height: 100vh;
    overflow: hidden;
}

.chat-container {
    display: flex;
    height: 100vh;
}

/* Sidebar */
.sidebar {
    width: 260px;
    background: #202123;
    display: flex;
    flex-direction: column;
    padding: 8px;
}

.sidebar-header {
    padding: 12px;
    margin-bottom: 8px;
}

.sidebar-header h2 {
    color: white;
    font-size: 1.2em;
    display: flex;
    align-items: center;
    gap: 10px;
}

.new-chat-btn {
    background: transparent;
    border: 1px solid hsla(0,0%,100%,.2);
    color: white;
    padding: 12px 16px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.95em;
    display: flex;
    align-items: center;
    gap: 10px;
    transition: all 0.2s;
    width: 100%;
    margin-bottom: 8px;
}

.new-chat-btn:hover {
    background: hsla(0,0%,100%,.1);
}

.sidebar-footer {
    margin-top: auto;
    padding: 12px;
    border-top: 1px solid hsla(0,0%,100%,.2);
    color: #acacbe;
    font-size: 0.85em;
}

/* Main Content */
.main-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    background: white;
}

.chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
}

/* Welcome Message */
.welcome-message {
    text-align: center;
    padding: 60px 20px;
    max-width: 600px;
    margin: 0 auto;
}

.bot-icon {
    width: 80px;
    height: 80px;
    background: linear-gradient(135deg, #10a37f 0%, #0e8c6f 100%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 20px;
    font-size: 2.5em;
    color: white;
}

.welcome-message h1 {
    color: #202123;
    font-size: 2em;
    margin-bottom: 12px;
    font-weight: 600;
}

.welcome-message p {
    color: #6e6e80;
    font-size: 1.1em;
}

/* Messages */
.message {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
    padding: 16px;
    max-width: 800px;
    margin-left: auto;
    margin-right: auto;
}

.bot-message {
    background: #f7f7f8;
    border-radius: 12px;
}

.user-message {
    background: white;
    flex-direction: row-reverse;
}

.message-icon {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: linear-gradient(135deg, #10a37f 0%, #0e8c6f 100%);
    color: white;
    font-size: 1.2em;
}

.user-icon {
    background: linear-gradient(135deg, #6b46c1 0%, #805ad5 100%);
}

.message-content {
    flex: 1;
}

.message-text {
    color: #374151;
    line-height: 1.6;
    font-size: 1em;
    white-space: pre-wrap;
    word-wrap: break-word;
}

/* Typing Indicator */
.typing-indicator {
    display: flex;
    gap: 4px;
    padding: 8px 0;
}

.typing-indicator span {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10a37f;
    animation: bounce 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) {
    animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
    animation-delay: -0.16s;
}

@keyframes bounce {
    0%, 80%, 100% {
        transform: scale(0);
        opacity: 0.5;
    }
    40% {
        transform: scale(1);
        opacity: 1;
    }
}

/* Input Area */
.input-area {
    padding: 20px;
    background: white;
    border-top: 1px solid #e5e7eb;
}

.input-wrapper {
    max-width: 800px;
    margin: 0 auto;
    display: flex;
    gap: 12px;
    align-items: flex-end;
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}

textarea {
    flex: 1;
    border: none;
    outline: none;
    resize: none;
    font-family: inherit;
    font-size: 1em;
    color: #374151;
    max-height: 200px;
    overflow-y: auto;
}

textarea::placeholder {
    color: #9ca3af;
}

.send-btn {
    width: 40px;
    height: 40px;
    border-radius: 8px;
    border: none;
    background: #10a37f;
    color: white;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s;
    flex-shrink: 0;
}

.send-btn:hover {
    background: #0e8c6f;
}

.send-btn:active {
    transform: scale(0.95);
}

/* Scrollbar */
.chat-messages::-webkit-scrollbar {
    width: 8px;
}

.chat-messages::-webkit-scrollbar-track {
    background: transparent;
}

.chat-messages::-webkit-scrollbar-thumb {
    background: #d1d5db;
    border-radius: 4px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
    background: #9ca3af;
}

/* Mobile Responsive */
@media (max-width: 768px) {
    .sidebar {
        display: none;
    }
    
    .message {
        padding: 12px;
    }
    
    .welcome-message {
        padding: 40px 20px;
    }
    
    .bot-icon {
        width: 60px;
        height: 60px;
        font-size: 2em;
    }
}
    """
    return css, 200, {'Content-Type': 'text/css'}

if __name__ == '__main__':
    print("\n" + "="*60)
    print("PYBOT CHATBOT - ChatGPT Style Interface".center(60))
    print("="*60)
    print("\nStarting server...")
    print("Open your browser and go to: http://localhost:5002")
    print("Press Ctrl+C to stop the server\n")
    app.run(debug=True, port=5002)