"""AI Client implementations for different providers"""

import logging
from typing import Optional, Dict, Any, List
from abc import ABC, abstractmethod
import json
import re


logger = logging.getLogger(__name__)


class AIClient(ABC):
    """Abstract base class for AI clients"""
    
    @abstractmethod
    def predict(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Send prompt to AI and get prediction response
        
        Args:
            prompt: Input prompt
        
        Returns:
            Parsed response dict or None if error
        """
        pass
    
    @staticmethod
    def parse_json_response(response: str) -> Optional[Dict[str, Any]]:
        """
        Parse JSON from AI response, handling various formats
        
        Args:
            response: AI response text
        
        Returns:
            Parsed JSON dict or None if parsing fails
        """
        try:
            # Try direct JSON parsing
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            logger.warning(f"Failed to parse JSON from response: {response[:100]}")
            return None


class DeepSeekClient(AIClient):
    """DeepSeek API client"""
    
    def __init__(self, api_key: str, model: str = "deepseek-chat", timeout: int = 30):
        """
        Initialize DeepSeek client
        
        Args:
            api_key: DeepSeek API key
            model: Model name
            timeout: Request timeout
        """
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self._client = None
    
    def _get_client(self):
        """Get or initialize OpenAI client (DeepSeek compatible)"""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.deepseek.com"
                )
                logger.info("DeepSeek client initialized")
            except ImportError:
                logger.error("OpenAI SDK not installed. Install with: pip install openai")
                raise
        return self._client
    
    def predict(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Get prediction from DeepSeek
        
        Args:
            prompt: Input prompt
        
        Returns:
            Parsed response or None
        """
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional prediction analyst. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                timeout=self.timeout
            )
            
            result_text = response.choices[0].message.content
            parsed = self.parse_json_response(result_text)
            
            if parsed:
                logger.info("DeepSeek prediction received successfully")
            
            return parsed
            
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            return None


class OpenAIClient(AIClient):
    """OpenAI API client"""
    
    def __init__(self, api_key: str, model: str = "gpt-4-turbo-preview", timeout: int = 30):
        """
        Initialize OpenAI client
        
        Args:
            api_key: OpenAI API key
            model: Model name
            timeout: Request timeout
        """
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self._client = None
    
    def _get_client(self):
        """Get or initialize OpenAI client"""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
                logger.info("OpenAI client initialized")
            except ImportError:
                logger.error("OpenAI SDK not installed. Install with: pip install openai")
                raise
        return self._client
    
    def predict(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Get prediction from OpenAI
        
        Args:
            prompt: Input prompt
        
        Returns:
            Parsed response or None
        """
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional prediction analyst. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                timeout=self.timeout
            )
            
            result_text = response.choices[0].message.content
            parsed = self.parse_json_response(result_text)
            
            if parsed:
                logger.info("OpenAI prediction received successfully")
            
            return parsed
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return None


class GeminiClient(AIClient):
    """Google Gemini API client"""
    
    def __init__(self, api_key: str, model: str = "gemini-3-pro-preview"):
        """
        Initialize Gemini client
        
        Args:
            api_key: Gemini API key
            model: Model name
        """
        self.api_key = api_key
        self.model = model
        self._client = None
    
    def _get_client(self):
        """Get or initialize Gemini client"""
        if self._client is None:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
                logger.info("Gemini client initialized")
            except ImportError:
                logger.error("Google GenAI SDK not installed. Install with: pip install google-genai")
                raise
        return self._client
    
    def predict(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Get prediction from Gemini
        
        Args:
            prompt: Input prompt
        
        Returns:
            Parsed response or None
        """
        try:
            client = self._get_client()
            response = client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            
            result_text = getattr(response, "text", None) or ""
            parsed = self.parse_json_response(result_text)
            
            if parsed:
                logger.info("Gemini prediction received successfully")
            
            return parsed
            
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return None


class GrokClient(AIClient):
    """XAI Grok API client"""
    
    def __init__(self, api_key: str, model: str = "grok-2"):
        """
        Initialize Grok client
        
        Args:
            api_key: Grok API key
            model: Model name
        """
        self.api_key = api_key
        self.model = model
        self._client = None
    
    def _get_client(self):
        """Get or initialize Grok client (OpenAI-compatible)"""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.x.ai/v1"
                )
                logger.info("Grok client initialized")
            except ImportError:
                logger.error("OpenAI SDK not installed. Install with: pip install openai")
                raise
        return self._client
    
    def predict(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Get prediction from Grok
        
        Args:
            prompt: Input prompt
        
        Returns:
            Parsed response or None
        """
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional prediction analyst. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            result_text = response.choices[0].message.content
            parsed = self.parse_json_response(result_text)
            
            if parsed:
                logger.info("Grok prediction received successfully")
            
            return parsed
            
        except Exception as e:
            logger.error(f"Grok API error: {e}")
            return None
