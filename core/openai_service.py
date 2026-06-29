import os
from openai import OpenAI
from openai.types.chat import ChatCompletionMessage

class OpenAIService:
    def __init__(self, model: str):
        self.client = OpenAI()
        self.model = model

    def add_user_message(self, messages: list, message):
        # Handle tool results
        if isinstance(message, list) and len(message) > 0 and isinstance(message[0], dict) and message[0].get("type") == "tool_result":
            for part in message:
                messages.append({
                    "role": "tool",
                    "tool_call_id": part["tool_use_id"],
                    "content": part["content"]
                })
        else:
            messages.append({
                "role": "user",
                "content": message
            })

    def add_assistant_message(self, messages: list, message):
        if isinstance(message, ChatCompletionMessage):
            msg_dict = {
                "role": "assistant",
            }
            if message.content is not None:
                msg_dict["content"] = message.content
            if message.tool_calls is not None:
                msg_dict["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    } for tc in message.tool_calls
                ]
            messages.append(msg_dict)
        else:
            messages.append({
                "role": "assistant",
                "content": message
            })

    def text_from_message(self, message) -> str:
        if isinstance(message, ChatCompletionMessage):
            return message.content or ""
        elif isinstance(message, dict):
            return message.get("content") or ""
        return str(message)

    def chat(
        self,
        messages,
        tools=None,
    ):
        params = {
            "model": self.model,
            "messages": messages,
        }

        if tools:
            openai_tools = []
            for tool in tools:
                openai_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool["name"],
                        "description": tool["description"],
                        "parameters": tool["input_schema"]
                    }
                })
            params["tools"] = openai_tools

        response = self.client.chat.completions.create(**params)
        return response.choices[0].message
