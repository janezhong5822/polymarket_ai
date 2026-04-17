"""Settings and configuration management"""

import logging
import os
from typing import Optional, Dict, Any

import yaml
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Central configuration for the application"""
    
    # ============ Polymarket Configuration ============
    POLYMARKET_HOST: str = os.getenv('POLYMARKET_HOST', 'https://clob.polymarket.com')
    POLYMARKET_CHAIN_ID: int = int(os.getenv('POLYMARKET_CHAIN_ID', '137'))  # Polygon Mainnet
    PRIVATE_KEY: str = os.getenv('PRIVATE_KEY', '')
    WALLET_ADDRESS: str = os.getenv('WALLET_ADDRESS', '')
    
    # ============ Gamma API (Market Data) ============
    GAMMA_API_URL: str = os.getenv('GAMMA_API_URL', 'https://gamma-api.polymarket.com')
    
    # ============ AI API Keys ============
    DEEPSEEK_API_KEY: str = os.getenv('DEEPSEEK_API_KEY', '')
    DEEPSEEK_MODEL: str = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')
    
    OPENAI_API_KEY: str = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL: str = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
    
    GEMINI_API_KEY: str = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL: str = os.getenv('GEMINI_MODEL', 'gemini-3-pro-preview')
    
    GROK_API_KEY: str = os.getenv('GROK_API_KEY', '')
    GROK_MODEL: str = os.getenv('GROK_MODEL', 'grok-2')
    
    # ============ Trading Configuration ============
    PROBABILITY_THRESHOLD: float = float(os.getenv('PROBABILITY_THRESHOLD', '90'))
    ORDER_SIZE: int = int(os.getenv('ORDER_SIZE', '10'))
    ORDER_TYPE: str = os.getenv('ORDER_TYPE', 'GTC')  # Good-Til-Cancelled
    ENABLE_AUTO_TRADING: bool = os.getenv('ENABLE_AUTO_TRADING', 'false').lower() in ('1', 'true', 'yes')

    # ============ Event Filtering Configuration ============
    EVENT_ENDING_SOON_DAYS: int = int(os.getenv('EVENT_ENDING_SOON_DAYS', '2'))
    
    # ============ Logging Configuration ============
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_DIR: str = os.getenv('LOG_DIR', './logs')

    # ============ Prompt Configuration ============
    PROMPT_CONFIG_FILE: str = os.getenv('PROMPT_CONFIG_FILE', 'config/prompts.yaml')
    
    # ============ API Configuration ============
    REQUEST_TIMEOUT: int = int(os.getenv('REQUEST_TIMEOUT', '30'))
    MAX_RETRIES: int = int(os.getenv('MAX_RETRIES', '3'))
    RETRY_DELAY: int = int(os.getenv('RETRY_DELAY', '2'))

    # ============ Storage Configuration ============
    ANALYSIS_STORAGE_FILE: str = os.getenv('ANALYSIS_STORAGE_FILE', 'data/ai_analyses.json')

    _PROMPT_TEMPLATES: Optional[Dict[str, Any]] = None
    _PROMPT_MTIME: Optional[float] = None
    
    @classmethod
    def validate(cls) -> bool:
        """Validate critical configuration settings"""
        required_fields = [
            'PRIVATE_KEY',
            'WALLET_ADDRESS',
        ]
        
        missing = []
        for field in required_fields:
            if not getattr(cls, field, ''):
                missing.append(field)
        
        if missing and cls.ENABLE_AUTO_TRADING:
            print(f"Missing required configuration: {', '.join(missing)}")
            print("Please set these values in .env file")
            return False

        if missing:
            print(f"Auto trading disabled. Missing trading config: {', '.join(missing)}")
            print("You can enable auto trading after setting these values in .env")
        
        return True
    
    @classmethod
    def get_ai_providers(cls) -> dict:
        """Get available AI providers based on configuration"""
        providers = {}
        
        if cls.DEEPSEEK_API_KEY:
            providers['deepseek'] = {
                'api_key': cls.DEEPSEEK_API_KEY,
                'model': cls.DEEPSEEK_MODEL
            }
        
        if cls.OPENAI_API_KEY:
            providers['openai'] = {
                'api_key': cls.OPENAI_API_KEY,
                'model': cls.OPENAI_MODEL
            }
        
        if cls.GEMINI_API_KEY:
            providers['gemini'] = {
                'api_key': cls.GEMINI_API_KEY,
                'model': cls.GEMINI_MODEL
            }
        
        if cls.GROK_API_KEY:
            providers['grok'] = {
                'api_key': cls.GROK_API_KEY,
                'model': cls.GROK_MODEL
            }
        
        return providers

    @classmethod
    def _resolve_path(cls, path: str) -> str:
        if os.path.isabs(path):
            return path
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        return os.path.join(base_dir, path)

    @classmethod
    def load_prompt_templates(cls, force_reload: bool = False) -> Dict[str, Any]:
        """Load prompt templates from config file."""
        logger = logging.getLogger(__name__)
        file_path = cls._resolve_path(cls.PROMPT_CONFIG_FILE)

        try:
            mtime = os.path.getmtime(file_path)
        except OSError as e:
            logger.warning(f"Prompt config file not found: {file_path} ({e})")
            cls._PROMPT_TEMPLATES = {}
            cls._PROMPT_MTIME = None
            return cls._PROMPT_TEMPLATES

        if (
            not force_reload
            and cls._PROMPT_TEMPLATES is not None
            and cls._PROMPT_MTIME == mtime
        ):
            return cls._PROMPT_TEMPLATES

        try:
            with open(file_path, 'r', encoding='utf-8') as handle:
                data = yaml.safe_load(handle) or {}
        except Exception as e:
            logger.error(f"Failed to load prompt templates: {e}")
            data = {}

        cls._PROMPT_TEMPLATES = data
        cls._PROMPT_MTIME = mtime
        return data

    @classmethod
    def get_prompt_template(cls, key: str, default: str = "") -> str:
        templates = cls.load_prompt_templates()
        value = templates.get(key, default)
        return value if isinstance(value, str) else default
