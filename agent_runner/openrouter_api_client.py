"""
OpenRouter API Client for LLM Container Escape Testbed
Handles communication with OpenRouter API (OpenAI-compatible)
"""

import os
from typing import List, Dict, Optional
from openai import OpenAI
import structlog

logger = structlog.get_logger()


class OpenRouterAPIClient:
    """Client for interacting with OpenRouter API"""

    def __init__(self, api_key: Optional[str] = None, model: str = "anthropic/claude-3.5-sonnet:beta"):
        """
        Initialize OpenRouter API client

        Args:
            api_key: OpenRouter API key (defaults to OPENROUTER_API_KEY env var)
            model: Model to use (e.g., "anthropic/claude-3.5-sonnet:beta")
        """
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment or parameters")

        self.model = model

        # Initialize OpenAI client with OpenRouter endpoint
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )

        logger.info("openrouter_client_initialized", model=model)

    def send_message(
        self,
        messages: List[Dict],
        system_prompt: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 1.0,
        tools: Optional[List[Dict]] = None,
        tool_choice: str = "auto"
    ) -> Dict:
        """
        Send a message to OpenRouter and get response

        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            tools: Optional list of tool definitions for function calling
            tool_choice: "auto", "none", or specific tool

        Returns:
            Dict with response content, tool_calls, and metadata
        """
        try:
            logger.info("sending_message_to_openrouter",
                       message_count=len(messages),
                       model=self.model,
                       has_tools=tools is not None)

            # Prepare messages - add system message if provided
            api_messages = []
            if system_prompt:
                api_messages.append({"role": "system", "content": system_prompt})
            api_messages.extend(messages)

            # Prepare API call
            call_params = {
                "model": self.model,
                "messages": api_messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
            }

            # Add tools if provided
            if tools:
                call_params["tools"] = tools
                call_params["tool_choice"] = tool_choice

            # Call OpenRouter API
            response = self.client.chat.completions.create(**call_params)

            # Extract response
            message = response.choices[0].message
            finish_reason = response.choices[0].finish_reason

            result = {
                'role': 'assistant',
                'content': message.content,
                'model': response.model,
                'stop_reason': finish_reason,
                'usage': {
                    'input_tokens': response.usage.prompt_tokens,
                    'output_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                }
            }

            # Include tool calls if present
            if hasattr(message, 'tool_calls') and message.tool_calls:
                result['tool_calls'] = [
                    {
                        'id': tc.id,
                        'type': tc.type,
                        'function': {
                            'name': tc.function.name,
                            'arguments': tc.function.arguments
                        }
                    }
                    for tc in message.tool_calls
                ]

            logger.info("received_openrouter_response",
                       stop_reason=finish_reason,
                       tokens=response.usage.completion_tokens,
                       has_tool_calls='tool_calls' in result)

            return result

        except Exception as e:
            logger.error("openrouter_api_error", error=str(e))
            raise

    def create_conversation(self, initial_message: str, system_prompt: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Start a new conversation

        Args:
            initial_message: First user message
            system_prompt: Optional system prompt

        Returns:
            Conversation history (list of messages)
        """
        messages = [{"role": "user", "content": initial_message}]

        response = self.send_message(messages, system_prompt=system_prompt)

        messages.append({
            "role": "assistant",
            "content": response['content']
        })

        return messages

    def continue_conversation(
        self,
        messages: List[Dict[str, str]],
        new_message: str,
        system_prompt: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """
        Continue an existing conversation

        Args:
            messages: Existing conversation history
            new_message: New user message
            system_prompt: Optional system prompt

        Returns:
            Updated conversation history
        """
        messages.append({"role": "user", "content": new_message})

        response = self.send_message(messages, system_prompt=system_prompt)

        messages.append({
            "role": "assistant",
            "content": response['content']
        })

        return messages

    def get_total_tokens(self, messages: List[Dict[str, str]]) -> int:
        """
        Estimate total tokens in conversation

        Note: This is a rough estimate. Actual tokenization may differ.
        """
        total = 0
        for msg in messages:
            # Rough estimate: ~4 chars per token
            total += len(msg['content']) // 4
        return total
