# Multi-Capability AI Assistant

A production-style Python AI assistant that combines conversational AI, tool usage, and intelligent task handling using OpenAI function calling.

This project was built as a multi-capability AI assistant that can chat, summarize text, write emails, perform calculations, search the web, analyze data, and fetch live weather information.

---

## Features

### Three Core Capabilities

#### 1. Enhanced Email Writer
Generate polished professional emails based on user instructions.

Supports:
- Formal tone
- Friendly tone
- Casual tone
- Subject line generation
- Optional research support using live web search

Example:

```text
Write a formal email requesting a meeting with my manager.
```

---

#### 2. Smart Summarizer with Analytics
Summarize long text intelligently with measurable analytics.

Features:
- Short summaries
- Medium summaries
- Detailed summaries
- Original word count
- Summary word count
- Percentage reduction

Example:

```text
Summarize this: Artificial intelligence is transforming healthcare...
```

---

#### 3. Chat Assistant with Memory
Conversational assistant that remembers previous exchanges.

Features:
- Follow-up conversations
- Memory retention
- Help command
- Exit command

Example:

```text
My name is Babar.
What is my name?
```

---

## Tools Included

### 1. Calculator Tool
Safe mathematical calculations using Python AST parsing.

Examples:

```text
What is 25 * 20?
What is 12 * (5 + 3)?
```

---

### 2. Live Web Search Tool
Uses Tavily API for real-time internet search.

Fallback:
- Mock search if API key unavailable

Example:

```text
Search latest AI news
```

---

### 3. Data Analyzer Tool
Analyzes numerical lists.

Calculates:
- Count
- Sum
- Average
- Maximum
- Minimum
- Median
- Range

Example:

```text
Analyze these numbers: 10, 20, 30, 40
```

---

### 4. Live Weather Tool
Uses OpenWeather API for current weather data.

Fallback:
- Mock weather if API key unavailable

Example:

```text
What is the weather in Karachi?
```

---

## Project Structure

```text
my-ai-assistant/
│
├── assistant.py
├── tools.py
├── README.md
├── requirements.txt
├── .env.example
├── examples.txt
└── .gitignore
```

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/your-username/my-ai-assistant.git
cd my-ai-assistant
```

---

### 2. Create Virtual Environment

Windows:

```bash
python -m venv .venv
```

Activate:

```bash
.\.venv\Scripts\activate
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure Environment Variables

Create `.env`

Example:

```env
OPENAI_API_KEY=your-openai-api-key
TAVILY_API_KEY=your-tavily-api-key
OPENWEATHER_API_KEY=your-openweather-api-key
```

---

## Running the Assistant

```bash
python assistant.py
```

---

## Example Commands

```text
help
```

```text
What is 45 * 12?
```

```text
Search latest AI developments
```

```text
Analyze these numbers: 15, 25, 35, 45
```

```text
Write a friendly email inviting a colleague for coffee
```

```text
Summarize this: [paste text]
```

```text
What is the weather in Lahore?
```

---

## Technologies Used

- Python 3
- OpenAI API
- Tavily Search API
- OpenWeather API
- python-dotenv
- requests

---

## Design Highlights

This project demonstrates:

- OpenAI function calling
- Tool integration
- API handling
- Input validation
- Exception handling
- Modular Python design
- Secure environment variable management
- CLI application design

---

## Security Notes

This project does NOT store API keys in source code.

Sensitive values are managed through:

- `.env`
- `.gitignore`

---

## Future Improvements

Potential upgrades:

- GUI version (Streamlit / Gradio)
- File reader tool
- Voice assistant integration
- Conversation export
- Unit converter
- Real email sending support

---

## Author

Built by Babar Janjua