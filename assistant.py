import json
import re
from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    calculate,
    web_search,
    analyze_data,
    get_weather
)


load_dotenv()
client = OpenAI()


class MultiCapabilityAssistant:
    """
    Multi-capability AI assistant with:
    1. Enhanced Email Writer
    2. Smart Summarizer with analytics
    3. Chat Assistant with memory
    """

    def __init__(self):
        self.conversation_history = []
        self.max_memory_messages = 10

        self.functions = {
            "calculate": calculate,
            "web_search": web_search,
            "analyze_data": analyze_data,
            "get_weather": get_weather
        }

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "calculate",
                    "description": "Perform safe mathematical calculations.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "Mathematical expression such as 25 * 20"
                            }
                        },
                        "required": ["expression"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the web for current or research-based information.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_data",
                    "description": "Analyze a list of numbers and return statistics.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "numbers": {
                                "type": "array",
                                "items": {"type": "number"},
                                "description": "List of numbers"
                            }
                        },
                        "required": ["numbers"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get current weather information for a city.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "location": {
                                "type": "string",
                                "description": "City name such as Karachi or Lahore"
                            }
                        },
                        "required": ["location"]
                    }
                }
            }
        ]

    # -----------------------------------
    # Main processing function
    # -----------------------------------
    def process(self, user_input):
        if not user_input.strip():
            return "Please enter a valid message."

        command = user_input.lower().strip()

        if command in ["exit", "quit"]:
            return "Goodbye! Thanks for using the AI Assistant."

        if command == "help":
            return self.get_help_text()

        try:
            if self._is_summary_request(user_input):
                return self.smart_summarizer(user_input)

            response = self._run_ai_with_tools(user_input)

            self._save_to_memory(user_input, response)

            return response

        except Exception as e:
            return f"Sorry, something went wrong: {str(e)}"

    # -----------------------------------
    # AI + tools function
    # -----------------------------------
    def _run_ai_with_tools(self, user_input):
        system_prompt = """
You are a professional Multi-Capability AI Assistant.

You have exactly three main capabilities:
1. Enhanced Email Writer
2. Smart Summarizer
3. Chat Assistant with Memory

You also have access to four tools:
1. Calculator
2. Web Search
3. Data Analyzer
4. Weather Tool

Behavior rules:
- Use tools when they are helpful.
- Use web_search when the user asks for research or current information.
- Use get_weather for weather questions.
- Use analyze_data for numerical lists and statistics.
- Use calculate for mathematical expressions.
- For emails, return a polished email with:
  Subject:
  Email Body:
- Support formal, friendly, and casual tones when email tone is requested.
- Keep responses clear, useful, and professional.
"""

        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(self.conversation_history)
        messages.append({"role": "user", "content": user_input})

        first_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=self.tools,
            tool_choice="auto"
        )

        response_message = first_response.choices[0].message

        if response_message.tool_calls:
            messages.append(response_message)

            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)

                function_to_call = self.functions.get(function_name)

                if function_to_call is None:
                    tool_result = json.dumps({
                        "error": f"Tool '{function_name}' not found."
                    })
                else:
                    tool_result = function_to_call(**arguments)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": tool_result
                })

            second_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )

            return second_response.choices[0].message.content

        return response_message.content

    # -----------------------------------
    # Smart summarizer with analytics
    # -----------------------------------
    def smart_summarizer(self, user_input):
        text_to_summarize = self._extract_summary_text(user_input)

        if len(text_to_summarize.split()) < 10:
            return "Please provide a longer text passage to summarize."

        summary_length = self._detect_summary_length(user_input)

        prompt = f"""
Summarize the following text in a {summary_length} style.

Important rules:
- The summary MUST be shorter than the original text.
- Short = 1 sentence only.
- Medium = 2 sentences maximum.
- Detailed = 3-4 sentences maximum.
- Do not add examples, explanations, or unsupported information.
- Preserve only the main meaning.

Text:
{text_to_summarize}
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a precise text summarization assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        summary = response.choices[0].message.content

        original_words = len(text_to_summarize.split())
        summary_words = len(summary.split())
        if summary_words >= original_words:
            reduction = 0.0
        else:
            reduction = round(
                ((original_words - summary_words) / original_words) * 100,
                2
            )

        final_output = f"""
Summary:
{summary}

Analytics:
- Original word count: {original_words}
- Summary word count: {summary_words}
- Reduction: {reduction}%
- Summary length: {summary_length}
"""

        self._save_to_memory(user_input, final_output)

        return final_output

    # -----------------------------------
    # Helper methods
    # -----------------------------------
    def _is_summary_request(self, user_input):
        keywords = ["summarize", "summary", "summarise"]
        return any(keyword in user_input.lower() for keyword in keywords)

    def _extract_summary_text(self, user_input):
        patterns = [
            r"summarize this:(.*)",
            r"summarise this:(.*)",
            r"summary:(.*)"
        ]

        for pattern in patterns:
            match = re.search(pattern, user_input, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()

        return user_input

    def _detect_summary_length(self, user_input):
        lowered = user_input.lower()

        if "detailed" in lowered or "long" in lowered:
            return "detailed"

        if "short" in lowered or "brief" in lowered:
            return "short"

        return "medium"

    def _save_to_memory(self, user_input, assistant_response):
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_response
        })

        if len(self.conversation_history) > self.max_memory_messages:
            self.conversation_history = self.conversation_history[-self.max_memory_messages:]

    def get_help_text(self):
        return """
======== AI Assistant Help ========

Three Capabilities:
1. Enhanced Email Writer
   Example: Write a formal email requesting a meeting with my manager.

2. Smart Summarizer with Analytics
   Example: Summarize this: Artificial intelligence is transforming healthcare...

3. Chat Assistant with Memory
   Example: My name is Babar.
   Follow-up: What is my name?

Four Tools:
- Calculator
- Web Search
- Data Analyzer
- Weather Tool

Example Tool Commands:
- What is 25 * 20?
- Search latest AI trends
- Analyze these numbers: 10, 20, 30, 40
- What is the weather in Karachi?

Commands:
- help
- exit

===================================
"""


if __name__ == "__main__":
    assistant = MultiCapabilityAssistant()

    print("\n===================================")
    print("   Multi-Capability AI Assistant")
    print("===================================")
    print("Type 'help' for options")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("You: ")

        response = assistant.process(user_input)

        print(f"\nAssistant: {response}\n")

        if user_input.lower().strip() in ["exit", "quit"]:
            break