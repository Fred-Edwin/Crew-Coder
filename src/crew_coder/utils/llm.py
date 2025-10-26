"""LLM interface for OpenAI and OpenRouter."""

import time
from typing import List, Dict, Tuple, Optional
import openai
import httpx
from crew_coder.utils.config import Config

# Model pricing (per 1M tokens)
PRICING = {
    "gpt-4o": {
        "input": 2.50,
        "output": 10.00,
    },
    "deepseek/deepseek-coder": {
        "input": 0.14,
        "output": 0.28,
    },
    "deepseek/deepseek-chat": {
        "input": 0.14,
        "output": 0.28,
    },
}


def call_llm(
    model: str,
    messages: List[Dict[str, str]],
    system_prompt: Optional[str] = None,
    provider: str = "openai",
    config: Optional[Config] = None,
    max_retries: int = 3,
) -> Tuple[str, int, int, float]:
    """
    Call LLM via OpenAI or OpenRouter with retry logic.

    Args:
        model: Model identifier (e.g., "gpt-4o", "deepseek/deepseek-coder")
        messages: Chat messages in OpenAI format
        system_prompt: Optional system prompt
        provider: "openai" or "openrouter"
        config: Configuration object (used to get API keys)
        max_retries: Maximum number of retries on failure

    Returns:
        Tuple of (response_text, input_tokens, output_tokens, cost)

    Raises:
        Exception: If API call fails after retries
    """
    if config is None:
        config = Config()
        config.load()

    # Add system prompt if provided
    if system_prompt:
        messages = [{"role": "system", "content": system_prompt}] + messages

    # Route to appropriate provider
    for attempt in range(max_retries):
        try:
            if provider == "openai":
                return _call_openai(model, messages, config)
            elif provider == "openrouter":
                return _call_openrouter(model, messages, config)
            else:
                raise ValueError(f"Unknown provider: {provider}")
        except Exception as e:
            if attempt < max_retries - 1:
                # Exponential backoff
                wait_time = 2 ** attempt
                time.sleep(wait_time)
            else:
                raise


def _call_openai(
    model: str, messages: List[Dict[str, str]], config: Config
) -> Tuple[str, int, int, float]:
    """
    Call OpenAI API.

    Args:
        model: Model identifier
        messages: Chat messages
        config: Configuration object

    Returns:
        Tuple of (response_text, input_tokens, output_tokens, cost)
    """
    api_key = config.get_api_key("openai")

    # Get model config
    temperature = config.get("agents.coordinator.temperature", 0.3)
    max_tokens = config.get("agents.coordinator.max_tokens", 4000)

    # Initialize OpenAI client
    client = openai.OpenAI(api_key=api_key)

    # Make API call
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )

    # Extract response
    response_text = response.choices[0].message.content
    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens

    # Calculate cost
    cost = calculate_cost(model, input_tokens, output_tokens)

    return response_text, input_tokens, output_tokens, cost


def _call_openrouter(
    model: str, messages: List[Dict[str, str]], config: Config
) -> Tuple[str, int, int, float]:
    """
    Call OpenRouter API.

    Args:
        model: Model identifier (e.g., "deepseek/deepseek-coder")
        messages: Chat messages
        config: Configuration object

    Returns:
        Tuple of (response_text, input_tokens, output_tokens, cost)
    """
    api_key = config.get_api_key("openrouter")

    # Get model config
    temperature = config.get("agents.junior_developer.temperature", 0.2)
    max_tokens = config.get("agents.junior_developer.max_tokens", 8000)

    # OpenRouter API endpoint
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    # Make API call
    with httpx.Client(timeout=60.0) as client:
        response = client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    # Extract response
    response_text = data["choices"][0]["message"]["content"]
    input_tokens = data["usage"]["prompt_tokens"]
    output_tokens = data["usage"]["completion_tokens"]

    # Calculate cost
    cost = calculate_cost(model, input_tokens, output_tokens)

    return response_text, input_tokens, output_tokens, cost


def calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """
    Calculate cost in dollars based on token usage.

    Args:
        model: Model identifier
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        Cost in dollars
    """
    # Get pricing for model
    pricing = PRICING.get(model)
    if not pricing:
        # Default to GPT-4o pricing if model not found
        pricing = PRICING["gpt-4o"]

    # Calculate cost
    input_cost = (input_tokens / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]

    return input_cost + output_cost


def estimate_tokens(text: str) -> int:
    """
    Rough estimation of token count for text.

    Args:
        text: Text to estimate

    Returns:
        Estimated token count (rough approximation: ~4 chars per token)
    """
    return len(text) // 4
