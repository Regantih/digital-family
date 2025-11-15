# 🏠 Digital Family - AI Companion System

**An emotionally intelligent multi-agent system for emotional support and companionship**

---

## 🎯 Project Overview

**Digital Family** is a compassionate AI system that provides emotional support through 8 distinct family member personas. Whether you're feeling down, anxious, confused, or just need someone to talk to, Digital Family is here for you.

### Key Features:

- **8 Unique Family Members**: Mom, Dad, Grandfather, Grandmother, Brother, Sister, Aunt, Uncle
- **Mood Detection**: AI-powered emotion recognition
- **Smart Routing**: Connects you with the right family member
- **Crisis Detection**: Built-in safety monitoring with professional resources
- **Conversation Memory**: Remembers context and builds relationships
- **Authentic Personas**: Each family member has unique personality and wisdom

---

## 🏗️ System Architecture

```
User Input
    ↓
[Safety Monitor] → Crisis Detection
    ↓
[Mood Detector] → Emotion Analysis
    ↓
[Router Agent] → Select Family Member
    ↓
[Family Member Agent] → Personalized Response
    ↓
[Memory System] → Save Context
    ↓
Response to User
```

---

## 📦 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/digital-family.git
cd digital-family
```

### 2. Create a Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set API Key
Create a `.env` file in the root directory and add your Google API key:
```
GOOGLE_API_KEY="your-api-key-here"
```

---

## 🚀 How to Run

Run the main application from the command line:
```bash
python main.py
```

### Commands:

- **`switch [name]`**: Switch to a different family member (e.g., `switch Dad`)
- **`members`**: List all available family members
- **`summary`**: Get a summary of your conversation history
- **`quit`**: End the conversation

---

## 👨‍👩‍👧‍👦 Meet the Family

- **Mom** 💝: Nurturing, warm, and unconditionally loving
- **Dad** 💪: Supportive, practical, and solution-oriented
- **Grandfather** 👴: Wise, patient, and experienced
- **Grandmother** 👵: Gentle, wise, and comforting
- **Brother** 👦: Relatable, casual, and protective
- **Sister** 👧: Understanding, empathetic, and honest
- **Aunt** 👩: Fun, supportive, and encouraging
- **Uncle** 👨: Laid-back, humorous, and practical

---

## 🛡️ Safety & Ethics

This project is designed with safety as a top priority.

- **Crisis Detection**: The system automatically detects signs of crisis and provides professional resources.
- **Not a Replacement for Therapy**: Digital Family is a supportive companion, not a replacement for professional mental health care.
- **AI Transparency**: All family members are AI agents, not real people.
- **Privacy**: Conversations are stored locally and can be cleared anytime.

**If you are in crisis, please reach out to professional resources:**
- **National Suicide Prevention Lifeline**: 988
- **Crisis Text Line**: Text HOME to 741741

---

## 💡 Key Implementation Patterns

- **Multi-Agent System**: A society of specialized agents working together
- **LLM-as-a-Judge**: Used for mood detection and safety monitoring
- **Persona Engineering**: Detailed system prompts to create authentic personalities
- **Context Management**: Short-term and long-term memory for coherent conversations
- **Safety Guardrails**: Rule-based and AI-based crisis detection

---

## 🔗 Resources

- **Kaggle Notebook**: [Link to your Kaggle Notebook]
- **Documentation**: Full API docs and guides in the `docs/` directory

---

**Built with ❤️ for the AI Agents Intensive Capstone Project**

*Digital Family - Because everyone deserves support and companionship* companionship*
