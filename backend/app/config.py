"""
Configuration management.
Loads from the project root .env file and resolves the active LLM provider.
"""

import os
from dotenv import load_dotenv

# Load the project root .env file.
# Path: MiroFish/.env (relative to backend/app/config.py)
project_root_env = os.path.join(os.path.dirname(__file__), '../../.env')

if os.path.exists(project_root_env):
    load_dotenv(project_root_env, override=True)
else:
    # Fallback: rely on ambient environment variables (production).
    load_dotenv(override=True)


def _resolve_llm_provider():
    """
    Pick the active LLM provider block based on LLM_PROVIDER.
    Returns a tuple: (provider_name, api_key, base_url, model_name).
    """
    provider = os.environ.get('LLM_PROVIDER', 'local').lower()

    if provider == 'openrouter':
        return (
            'openrouter',
            os.environ.get('LLM_OPENROUTER_API_KEY'),
            os.environ.get('LLM_OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1'),
            os.environ.get('LLM_OPENROUTER_MODEL_NAME'),
        )

    # Default: local OpenAI-compatible server (MLX / LM Studio / Ollama / vLLM).
    return (
        'local',
        os.environ.get('LLM_LOCAL_API_KEY', 'not-needed'),
        os.environ.get('LLM_LOCAL_BASE_URL', 'http://localhost:1234/v1'),
        os.environ.get('LLM_LOCAL_MODEL_NAME'),
    )


class Config:
    """Flask configuration."""

    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mirofish-secret-key')
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'

    # JSON: disable ASCII escaping so non-ASCII characters render directly.
    JSON_AS_ASCII = False

    # LLM provider resolution (active block from LLM_PROVIDER).
    LLM_PROVIDER, LLM_API_KEY, LLM_BASE_URL, LLM_MODEL_NAME = _resolve_llm_provider()

    # Zep
    ZEP_API_KEY = os.environ.get('ZEP_API_KEY')

    # File upload
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '../uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'md', 'txt', 'markdown'}

    # Text processing
    DEFAULT_CHUNK_SIZE = 500
    DEFAULT_CHUNK_OVERLAP = 50

    # OASIS simulation
    OASIS_DEFAULT_MAX_ROUNDS = int(os.environ.get('OASIS_DEFAULT_MAX_ROUNDS', '10'))
    OASIS_SIMULATION_DATA_DIR = os.path.join(os.path.dirname(__file__), '../uploads/simulations')

    # OASIS platform action sets
    OASIS_TWITTER_ACTIONS = [
        'CREATE_POST', 'LIKE_POST', 'REPOST', 'FOLLOW', 'DO_NOTHING', 'QUOTE_POST'
    ]
    OASIS_REDDIT_ACTIONS = [
        'LIKE_POST', 'DISLIKE_POST', 'CREATE_POST', 'CREATE_COMMENT',
        'LIKE_COMMENT', 'DISLIKE_COMMENT', 'SEARCH_POSTS', 'SEARCH_USER',
        'TREND', 'REFRESH', 'DO_NOTHING', 'FOLLOW', 'MUTE'
    ]

    # Report Agent
    REPORT_AGENT_MAX_TOOL_CALLS = int(os.environ.get('REPORT_AGENT_MAX_TOOL_CALLS', '5'))
    REPORT_AGENT_MAX_REFLECTION_ROUNDS = int(os.environ.get('REPORT_AGENT_MAX_REFLECTION_ROUNDS', '2'))
    REPORT_AGENT_TEMPERATURE = float(os.environ.get('REPORT_AGENT_TEMPERATURE', '0.5'))

    @classmethod
    def validate(cls):
        """Validate required configuration. Returns a list of error strings."""
        errors = []
        provider_upper = cls.LLM_PROVIDER.upper()
        if not cls.LLM_API_KEY:
            errors.append(f"LLM_{provider_upper}_API_KEY is not set")
        if not cls.LLM_MODEL_NAME:
            errors.append(f"LLM_{provider_upper}_MODEL_NAME is not set")
        if not cls.ZEP_API_KEY:
            errors.append("ZEP_API_KEY is not set")
        return errors
