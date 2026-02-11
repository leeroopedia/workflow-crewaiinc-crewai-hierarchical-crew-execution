"""
Configuration loader for crew settings.

Reads YAML configuration files and merges them with environment variables
so that API keys and model identifiers can be overridden at runtime.
"""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


def load_config(config_path: str | Path = "config/default.yaml") -> dict[str, Any]:
    """Load crew configuration from a YAML file.

    Environment variables are loaded from a `.env` file (if present) and
    can override specific configuration values:
      - OPENAI_API_KEY: OpenAI API key
      - MANAGER_LLM: Override the manager LLM model
      - SPECIALIST_LLM: Override the specialist agent LLM model

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Dictionary with merged configuration values.
    """
    load_dotenv()

    config_path = Path(config_path)
    if not config_path.exists():
        return _default_config()

    with open(config_path, "r") as f:
        config = yaml.safe_load(f) or {}

    # Allow environment variable overrides
    if os.getenv("MANAGER_LLM"):
        config.setdefault("manager", {})["llm"] = os.getenv("MANAGER_LLM")
    if os.getenv("SPECIALIST_LLM"):
        config.setdefault("specialists", {})["llm"] = os.getenv("SPECIALIST_LLM")

    return config


def _default_config() -> dict[str, Any]:
    """Return default configuration when no config file is found."""
    return {
        "manager": {
            "llm": "openai/gpt-4o",
            "use_custom_agent": True,
        },
        "specialists": {
            "llm": "openai/gpt-4o-mini",
        },
        "crew": {
            "verbose": True,
            "memory": False,
            "planning": False,
        },
    }
