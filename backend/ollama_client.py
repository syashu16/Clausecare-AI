"""
Ollama Client for ClauseCare
Handles communication with locally running Ollama instance
"""

import os
import json
import time
import requests
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

load_dotenv()


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 120
    ):
        self.base_url = base_url or os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.model = model or os.getenv('OLLAMA_MODEL', 'llama2')
        self.timeout = timeout
        
        # Remove trailing slash
        if self.base_url.endswith('/'):
            self.base_url = self.base_url[:-1]
    
    def health_check(self) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        stream: bool = False,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        system: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate text completion using Ollama
        
        Args:
            prompt: Input prompt
            model: Model name (defaults to self.model)
            stream: Whether to stream response (not implemented)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            system: System prompt
            **kwargs: Additional Ollama parameters
            
        Returns:
            {
                "response": str,
                "model": str,
                "created_at": str,
                "done": bool,
                "total_duration": int,
                "eval_count": int
            }
        """
        start_time = time.time()
        
        model_name = model or self.model
        
        # Build request payload
        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False,  # Always disable streaming for now
            "options": {
                "temperature": temperature,
            }
        }
        
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        
        if system:
            payload["system"] = system
        
        # Add any additional options
        for key, value in kwargs.items():
            if key not in payload:
                payload["options"][key] = value
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Add latency
            latency_ms = int((time.time() - start_time) * 1000)
            result['latency_ms'] = latency_ms
            
            return result
            
        except requests.exceptions.Timeout:
            raise Exception(f"Ollama request timed out after {self.timeout}s")
        except requests.exceptions.ConnectionError:
            raise Exception(f"Cannot connect to Ollama at {self.base_url}. Is Ollama running?")
        except Exception as e:
            raise Exception(f"Ollama generation failed: {str(e)}")
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Chat completion using Ollama
        
        Args:
            messages: List of message dicts with 'role' and 'content'
                     e.g. [{"role": "user", "content": "Hello"}]
            model: Model name
            temperature: Sampling temperature
            **kwargs: Additional parameters
            
        Returns:
            Response dict with 'message' containing assistant's reply
        """
        start_time = time.time()
        
        model_name = model or self.model
        
        payload = {
            "model": model_name,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            }
        }
        
        # Add any additional options
        for key, value in kwargs.items():
            if key not in payload:
                payload["options"][key] = value
        
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Add latency
            latency_ms = int((time.time() - start_time) * 1000)
            result['latency_ms'] = latency_ms
            
            return result
            
        except Exception as e:
            raise Exception(f"Ollama chat failed: {str(e)}")
    
    def embed(
        self,
        text: str,
        model: Optional[str] = None
    ) -> List[float]:
        """
        Generate embeddings using Ollama
        
        Args:
            text: Text to embed
            model: Embedding model (defaults to self.model)
            
        Returns:
            List of floats representing the embedding vector
        """
        model_name = model or self.model
        
        payload = {
            "model": model_name,
            "prompt": text
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get('embedding', [])
            
        except Exception as e:
            raise Exception(f"Ollama embedding failed: {str(e)}")
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List available models in Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            return response.json().get('models', [])
        except Exception as e:
            raise Exception(f"Failed to list models: {str(e)}")


# Global instance
_ollama_client = None


def get_ollama_client() -> OllamaClient:
    """Get or create global Ollama client instance"""
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = OllamaClient()
    return _ollama_client
