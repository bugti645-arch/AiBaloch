"""
Created by: @pyabrodie for Mahdi

Features:
✅ Chat with Claude Opus 4.6
✅ Send code files for review
✅ Conversation history
✅ Multiple users support
"""
import telebot
from telebot import types
import requests
import json
import os

# ═══════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════

BOT_TOKEN = "8433943537:AAGgxKTGRm4TwDNrKOY1B5abjteJLTmH9IM"  # ضع توكن البوت هنا
OPENROUTER_API_KEY = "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"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Popular AI Models
MODELS = {
    "claude_opus": {
        "name": "Claude Opus 4.6",
        "id": "anthropic/claude-opus-4.6",
        "emoji": "🔵"
    },
    "claude_sonnet": {
        "name": "Claude Sonnet 4.5",
        "id": "anthropic/claude-sonnet-4.5",
        "emoji": "🟣"
    },
    "gpt4_turbo": {
        "name": "GPT-4 Turbo",
        "id": "openai/gpt-4-turbo",
        "emoji": "🟢"
    },
    "gpt4o": {
        "name": "GPT-4o",
        "id": "openai/gpt-4o",
        "emoji": "🔴"
    },
    "gemini": {
        "name": "Gemini Pro",
        "id": "google/gemini-pro",
        "emoji": "🌟"
    },
    "deepseek": {
        "name": "DeepSeek V3",
        "id": "deepseek/deepseek-chat",
        "emoji": "🧠"
    },
    "llama": {
        "name": "LLaMA 3.1 405B",
        "id": "meta-llama/llama-3.1-405b-instruct",
        "emoji": "🦙"
    },
    "mistral": {
        "name": "Mistral Large",
        "id": "mistralai/mistral-large",
        "emoji": "⚡"
    }
}

DEFAULT_MODEL = "claude_opus"

bot = telebot.TeleBot(BOT_TOKEN)

# Store conversation history and selected model per user
user_conversations = {}
user_models = {}  # {user_id: model_key}

# ═══════════════════════════════════════════════════════════
# CLAUDE API FUNCTIONS
# ═══════════════════════════════════════════════════════════

def call_claude(messages, model_key):
    """Call AI API via OpenRouter with selected model"""
    
    model_id = MODELS[model_key]["id"]
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model_id,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 4000
    }
    
    try:
        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            return data['choices'][0]['message']['content']
        else:
            return f"❌ Error: {response.status_code}\n{response.text}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

# ═══════════════════════════════════════════════════════════
# BOT COMMANDS
# ═══════════════════════════════════════════════════════════

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    
    # Initialize conversation
    if user_id not in user_conversations:
        user_conversations[user_id] = []
    
    # Set default model if not set
    if user_id not in user_models:
        user_models[user_id] = DEFAULT_MODEL
    
    welcome_text = """
🤖 <b>AI Chat Bot (OpenRouter)</b>

Welcome! Chat with multiple AI models.

<b>Commands:</b>
💬 Just send a message to chat
🤖 /model - Choose AI model
📁 Send code files for review
🔄 /new - Start new conversation
📊 /history - View history
❓ /help - Show help

<b>Current Model:</b>
{emoji} {model_name}

💎 Created by @pyabrodie
"""
    
    current_model = user_models[user_id]
    model_info = MODELS[current_model]
    
    welcome_text = welcome_text.format(
        emoji=model_info["emoji"],
        model_name=model_info["name"]
    )
    
    bot.send_message(message.chat.id, welcome_text, parse_mode='HTML')

@bot.message_handler(commands=['model'])
def select_model(message):
    """Show model selection menu"""
    user_id = message.from_user.id
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = []
    for key, info in MODELS.items():
        btn_text = f"{info['emoji']} {info['name']}"
        buttons.append(types.InlineKeyboardButton(btn_text, callback_data=f"model_{key}"))
    
    # Add buttons in rows of 2
    for i in range(0, len(buttons), 2):
        if i + 1 < len(buttons):
            markup.row(buttons[i], buttons[i+1])
        else:
            markup.row(buttons[i])
    
    current_model = user_models.get(user_id, DEFAULT_MODEL)
    current_info = MODELS[current_model]
    
    bot.send_message(
        message.chat.id,
        f"🤖 <b>Select AI Model</b>\n\n"
        f"Current: {current_info['emoji']} {current_info['name']}\n\n"
        f"Choose a new model:",
        parse_mode='HTML',
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("model_"))
def model_selected(call):
    """Handle model selection"""
    user_id = call.from_user.id
    model_key = call.data.replace("model_", "")
    
    if model_key in MODELS:
        user_models[user_id] = model_key
        model_info = MODELS[model_key]
        
        # Clear conversation history when changing models
        user_conversations[user_id] = []
        
        bot.edit_message_text(
            f"✅ <b>Model Changed!</b>\n\n"
            f"{model_info['emoji']} Now using: <b>{model_info['name']}</b>\n\n"
            f"Conversation history cleared.\n"
            f"Send a message to start chatting!",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='HTML'
        )

@bot.message_handler(commands=['help'])
def help_command(message):
    help_text = """
📖 <b>How to use:</b>

<b>🤖 Choose Model:</b>
Use /model to select from 8 popular AI models:
• Claude Opus 4.6 & Sonnet 4.5
• GPT-4 Turbo & GPT-4o
• Gemini Pro
• DeepSeek V3
• LLaMA 3.1 405B
• Mistral Large

<b>💬 Chat:</b>
Just send any message and get AI response.

<b>📁 Send Files:</b>
Send any code file for analysis.

<b>🔄 New Conversation:</b>
Use /new to clear history and start fresh.

💎 @pyabrodie
"""
    bot.send_message(message.chat.id, help_text, parse_mode='HTML')

@bot.message_handler(commands=['new'])
def new_conversation(message):
    user_id = message.from_user.id
    user_conversations[user_id] = []
    bot.send_message(message.chat.id, 
                    "✅ <b>New conversation started!</b>\n\nAll history cleared.",
                    parse_mode='HTML')

@bot.message_handler(commands=['history'])
def show_history(message):
    user_id = message.from_user.id
    
    if user_id not in user_conversations or not user_conversations[user_id]:
        bot.send_message(message.chat.id, "📭 No conversation history yet.")
        return
    
    history = user_conversations[user_id]
    
    history_text = f"📊 <b>Conversation History</b> ({len(history)} messages)\n\n"
    
    for i, msg in enumerate(history[-10:], 1):  # Show last 10 messages
        role = msg['role'].upper()
        content = msg['content'][:100] + "..." if len(msg['content']) > 100 else msg['content']
        history_text += f"<b>{i}. {role}:</b>\n{content}\n\n"
    
    bot.send_message(message.chat.id, history_text, parse_mode='HTML')

# ═══════════════════════════════════════════════════════════
# MESSAGE HANDLERS
# ═══════════════════════════════════════════════════════════

@bot.message_handler(content_types=['text'])
def handle_message(message):
    user_id = message.from_user.id
    user_message = message.text
    
    # Initialize if needed
    if user_id not in user_conversations:
        user_conversations[user_id] = []
    if user_id not in user_models:
        user_models[user_id] = DEFAULT_MODEL
    
    # Add user message to history
    user_conversations[user_id].append({
        "role": "user",
        "content": user_message
    })
    
    # Send "typing" action
    bot.send_chat_action(message.chat.id, 'typing')
    
    # Get user's selected model
    model_key = user_models[user_id]
    model_info = MODELS[model_key]
    
    # Call AI API
    response = call_claude(user_conversations[user_id], model_key)
    
    # Add assistant response to history
    user_conversations[user_id].append({
        "role": "assistant",
        "content": response
    })
    
    # Add model indicator to response
    response_with_model = f"{model_info['emoji']} <b>{model_info['name']}</b>\n\n{response}"
    
    # Send response (split if too long)
    if len(response_with_model) > 4000:
        # Send model info first
        bot.send_message(message.chat.id, 
                        f"{model_info['emoji']} <b>{model_info['name']}</b>",
                        parse_mode='HTML')
        # Then send response in chunks
        for i in range(0, len(response), 4000):
            chunk = response[i:i+4000]
            bot.send_message(message.chat.id, chunk)
    else:
        bot.send_message(message.chat.id, response_with_model, parse_mode='HTML')

@bot.message_handler(content_types=['document'])
def handle_document(message):
    user_id = message.from_user.id
    
    # Initialize if needed
    if user_id not in user_conversations:
        user_conversations[user_id] = []
    
    try:
        # Get file info
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # Try to decode as text
        try:
            file_content = downloaded_file.decode('utf-8')
        except:
            file_content = downloaded_file.decode('latin-1')
        
        file_name = message.document.file_name
        
        # Create prompt with file content
        prompt = f"""I received a file named: {file_name}

Please review this code:

```
{file_content[:8000]}  
```

Provide:
1. Code analysis
2. Any issues or bugs
3. Suggestions for improvement
4. Best practices recommendations
"""
        
        # Add to conversation
        user_conversations[user_id].append({
            "role": "user",
            "content": prompt
        })
        
        # Send "typing" action
        bot.send_chat_action(message.chat.id, 'typing')
        
        # Call Claude
        response = call_claude(user_conversations[user_id])
        
        # Add response to history
        user_conversations[user_id].append({
            "role": "assistant",
            "content": response
        })
        
        # Send response
        bot.send_message(message.chat.id, 
                        f"📁 <b>File Analysis: {file_name}</b>\n\n{response}",
                        parse_mode='HTML')
        
    except Exception as e:
        bot.send_message(message.chat.id, 
                        f"❌ Error processing file: {str(e)}")

# ═══════════════════════════════════════════════════════════
# RUN BOT
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("="*50)
    print("🤖 AI Chat Bot (OpenRouter)")
    print("="*50)
    print(f"✅ {len(MODELS)} AI Models Available:")
    for key, info in MODELS.items():
        print(f"   {info['emoji']} {info['name']}")
    print("="*50)
    print("✅ Bot is running...")
    print("="*50)
    
    bot.infinity_polling()
