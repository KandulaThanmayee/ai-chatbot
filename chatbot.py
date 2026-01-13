from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

# HTML template embedded in Flask
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Voice AI Chatbot</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .chat-container {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            width: 100%;
            max-width: 500px;
            height: 650px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .chat-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 24px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }
        
        .chat-header h1 {
            font-size: 24px;
            font-weight: 600;
            margin-bottom: 6px;
        }
        
        .chat-header p {
            font-size: 14px;
            opacity: 0.9;
        }
        
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fd;
            scroll-behavior: smooth;
        }
        
        .chat-messages::-webkit-scrollbar {
            width: 6px;
        }
        
        .chat-messages::-webkit-scrollbar-thumb {
            background: #cbd5e0;
            border-radius: 3px;
        }
        
        .message {
            margin-bottom: 16px;
            display: flex;
            animation: slideIn 0.3s ease-out;
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .message.user {
            justify-content: flex-end;
        }
        
        .message-bubble {
            max-width: 75%;
            padding: 12px 16px;
            border-radius: 18px;
            word-wrap: break-word;
            line-height: 1.5;
        }
        
        .message.user .message-bubble {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }
        
        .message.bot .message-bubble {
            background: white;
            color: #2d3748;
            border: 1px solid #e2e8f0;
            border-bottom-left-radius: 4px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        }
        
        .message.voice .message-bubble {
            background: linear-gradient(135deg, #38b2ac 0%, #319795 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }
        
        .typing-indicator {
            display: none;
            padding: 12px 16px;
            background: white;
            border-radius: 18px;
            border-bottom-left-radius: 4px;
            width: fit-content;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        }
        
        .typing-indicator.active {
            display: block;
        }
        
        .typing-indicator span {
            height: 8px;
            width: 8px;
            background: #a0aec0;
            border-radius: 50%;
            display: inline-block;
            margin: 0 2px;
            animation: typing 1.4s infinite;
        }
        
        .typing-indicator span:nth-child(2) {
            animation-delay: 0.2s;
        }
        
        .typing-indicator span:nth-child(3) {
            animation-delay: 0.4s;
        }
        
        @keyframes typing {
            0%, 60%, 100% {
                transform: translateY(0);
            }
            30% {
                transform: translateY(-10px);
            }
        }
        
        .chat-input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #e2e8f0;
        }
        
        .input-wrapper {
            display: flex;
            gap: 10px;
            align-items: center;
        }
        
        .text-input {
            flex: 1;
            padding: 14px 18px;
            border: 2px solid #e2e8f0;
            border-radius: 24px;
            font-size: 15px;
            outline: none;
            transition: all 0.3s;
            background: #f7fafc;
        }
        
        .text-input:focus {
            border-color: #667eea;
            background: white;
        }
        
        .btn {
            width: 50px;
            height: 50px;
            border: none;
            border-radius: 50%;
            cursor: pointer;
            font-size: 20px;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .btn:hover {
            transform: scale(1.05);
        }
        
        .btn:active {
            transform: scale(0.95);
        }
        
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .send-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .voice-btn {
            background: linear-gradient(135deg, #38b2ac 0%, #319795 100%);
            color: white;
            position: relative;
        }
        
        .voice-btn.recording {
            background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);
            animation: pulse 1.5s infinite;
        }
        
        @keyframes pulse {
            0%, 100% {
                box-shadow: 0 0 0 0 rgba(245, 101, 101, 0.7);
            }
            50% {
                box-shadow: 0 0 0 15px rgba(245, 101, 101, 0);
            }
        }
        
        .voice-status {
            position: absolute;
            bottom: -25px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 11px;
            color: #718096;
            white-space: nowrap;
            font-weight: 500;
        }
        
        .welcome-message {
            text-align: center;
            padding: 40px 20px;
            color: #718096;
        }
        
        .welcome-message h2 {
            font-size: 20px;
            color: #2d3748;
            margin-bottom: 10px;
        }
        
        .features {
            display: flex;
            gap: 12px;
            justify-content: center;
            margin-top: 20px;
            flex-wrap: wrap;
        }
        
        .feature-tag {
            background: #edf2f7;
            padding: 6px 12px;
            border-radius: 12px;
            font-size: 12px;
            color: #4a5568;
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 AI Chatbot</h1>
            <p>Type or speak your message</p>
        </div>
        
        <div class="chat-messages" id="chatMessages">
            <div class="welcome-message">
                <h2>👋 Welcome!</h2>
                <p>I'm your AI assistant. How can I help you today?</p>
                <div class="features">
                    <span class="feature-tag">💬 Text Chat</span>
                    <span class="feature-tag">🎤 Voice Input</span>
                    <span class="feature-tag">🧠 AI-Powered</span>
                </div>
            </div>
        </div>
        
        <div class="chat-input-area">
            <div class="input-wrapper">
                <input 
                    type="text" 
                    class="text-input" 
                    id="textInput" 
                    placeholder="Type your message..."
                    autocomplete="off"
                />
                <button class="btn send-btn" id="sendBtn" title="Send message">
                    ➤
                </button>
                <button class="btn voice-btn" id="voiceBtn" title="Voice input">
                    🎤
                    <span class="voice-status" id="voiceStatus"></span>
                </button>
            </div>
        </div>
    </div>

    <script>
        const chatMessages = document.getElementById('chatMessages');
        const textInput = document.getElementById('textInput');
        const sendBtn = document.getElementById('sendBtn');
        const voiceBtn = document.getElementById('voiceBtn');
        const voiceStatus = document.getElementById('voiceStatus');
        
        let isRecording = false;
        let recognition = null;
        
        // Initialize Speech Recognition
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';
            
            recognition.onstart = () => {
                isRecording = true;
                voiceBtn.classList.add('recording');
                voiceBtn.textContent = '⏹️';
                voiceStatus.textContent = 'Listening...';
            };
            
            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                addMessage(transcript, 'voice');
                generateAIResponse(transcript);
            };
            
            recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                voiceStatus.textContent = 'Error occurred';
                setTimeout(() => voiceStatus.textContent = '', 2000);
            };
            
            recognition.onend = () => {
                isRecording = false;
                voiceBtn.classList.remove('recording');
                voiceBtn.textContent = '🎤';
                voiceStatus.textContent = '';
            };
        }
        
        function addMessage(text, type = 'user') {
            const welcomeMsg = chatMessages.querySelector('.welcome-message');
            if (welcomeMsg) {
                welcomeMsg.remove();
            }
            
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            
            const bubble = document.createElement('div');
            bubble.className = 'message-bubble';
            bubble.textContent = text;
            
            messageDiv.appendChild(bubble);
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function showTyping() {
            const typing = document.createElement('div');
            typing.className = 'typing-indicator active';
            typing.id = 'typingIndicator';
            typing.innerHTML = '<span></span><span></span><span></span>';
            chatMessages.appendChild(typing);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function hideTyping() {
            const typing = document.getElementById('typingIndicator');
            if (typing) typing.remove();
        }
        
        async function generateAIResponse(userMessage) {
            showTyping();
            sendBtn.disabled = true;
            voiceBtn.disabled = true;
            
            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ message: userMessage })
                });
                
                const data = await response.json();
                hideTyping();
                
                if (data.response) {
                    addMessage(data.response, 'bot');
                } else {
                    addMessage('Sorry, I encountered an error.', 'bot');
                }
                
            } catch (error) {
                hideTyping();
                console.error('Error:', error);
                addMessage('Sorry, I encountered an error connecting to the server.', 'bot');
            } finally {
                sendBtn.disabled = false;
                voiceBtn.disabled = false;
            }
        }
        
        function sendMessage() {
            const message = textInput.value.trim();
            if (!message) return;
            
            addMessage(message, 'user');
            textInput.value = '';
            generateAIResponse(message);
        }
        
        sendBtn.addEventListener('click', sendMessage);
        
        textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !sendBtn.disabled) {
                sendMessage();
            }
        });
        
        voiceBtn.addEventListener('click', () => {
            if (!recognition) {
                alert('Speech recognition is not supported in your browser. Please use Chrome, Edge, or Safari.');
                return;
            }
            
            if (voiceBtn.disabled) return;
            
            if (isRecording) {
                recognition.stop();
            } else {
                recognition.start();
            }
        });
        
        textInput.focus();
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Get AI response
        ai_response = get_ai_response(user_message)
        
        return jsonify({'response': ai_response})
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'response': 'Sorry, I encountered an error processing your request.'}), 500

def get_ai_response(message):
    """Generate intelligent responses based on user input"""
    msg = message.lower()
    
    # Greetings
    if any(word in msg for word in ['hello', 'hi', 'hey', 'greetings']):
        return "Hello! I'm your AI assistant. How can I help you today? 😊"
    
    # How are you
    if 'how are you' in msg:
        return "I'm doing great, thank you for asking! I'm here and ready to help you with any questions or tasks you have."
    
    # Identity
    if 'your name' in msg or 'who are you' in msg:
        return "I'm an AI assistant chatbot designed to help answer questions and have conversations with you!"
    
    # Time
    if 'time' in msg and 'what' in msg:
        return f"The current time is {datetime.now().strftime('%I:%M %p')}."
    
    # Date
    if ('date' in msg or 'today' in msg) and ('what' in msg or 'is' in msg):
        return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."
    
    # Weather
    if 'weather' in msg:
        if 'austin' in msg:
            return "I don't have real-time weather data, but Austin typically has warm weather! For current conditions, I'd recommend checking a weather service like weather.com or your local weather app."
        return "I don't have access to real-time weather data. What city are you asking about? You can check weather.com or your local weather service for accurate forecasts."
    
    # Earth
    if 'earth' in msg or 'planet earth' in msg:
        return "Earth is the third planet from the Sun and the only known planet to harbor life. It's approximately 4.5 billion years old, has a diameter of about 12,742 km (7,918 miles), and is home to millions of species. About 71% of Earth's surface is covered by water."
    
    # Help
    if 'help' in msg or 'what can you do' in msg or 'capabilities' in msg:
        return "I can help you with many things! I can answer questions about various topics, provide information, have conversations, tell you the time and date, and more. I also support voice input - just click the microphone button! 🎤 What would you like to know?"
    
    # Thank you
    if 'thank' in msg:
        return "You're very welcome! Is there anything else I can help you with?"
    
    # Goodbye
    if any(word in msg for word in ['bye', 'goodbye', 'see you', 'farewell']):
        return "Goodbye! Feel free to come back anytime you need help. Have a wonderful day! 👋"
    
    # Voice
    if 'voice' in msg or 'microphone' in msg or 'speak' in msg:
        return "Yes! You can use voice input by clicking the microphone button (🎤). Just speak naturally after clicking it, and I'll understand you. Click the stop button when you're done!"
    
    # Jokes
    if 'joke' in msg or 'funny' in msg:
        jokes = [
            "Why did the AI go to therapy? It had too many neural issues! 😄",
            "What do you call an AI that sings? A-Dell! 🎵",
            "Why don't robots ever get lost? They always follow the right algorithm! 🗺️",
            "What's an AI's favorite snack? Computer chips! 🍪"
        ]
        import random
        return random.choice(jokes)
    
    # Math questions
    if any(word in msg for word in ['calculate', 'plus', 'minus', 'multiply', 'divide', '+', '-', '*', '/']):
        return "I can help with basic questions, but for complex calculations, I'd recommend using a calculator or asking me about specific math concepts!"
    
    # Programming
    if any(word in msg for word in ['code', 'programming', 'python', 'javascript', 'html']):
        return "I can discuss programming concepts! What specific programming topic or language would you like to know about?"
    
    # Default responses for general queries
    default_responses = [
        "That's an interesting question! Could you provide more details so I can give you a better answer?",
        "I'd be happy to help with that! Can you tell me a bit more about what you're looking for?",
        "Interesting topic! What specifically would you like to know about that?",
        "I'm here to help! Could you rephrase or provide more context about your question?",
        "Thanks for asking! To give you the best answer, could you elaborate a bit more?"
    ]
    
    import random
    return random.choice(default_responses)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)