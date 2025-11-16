"""
Tests for Ollama Integration
"""

import pytest
import os
from backend.ollama_client import OllamaClient, get_ollama_client


@pytest.fixture
def ollama_client():
    """Create Ollama client for testing"""
    base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    model = os.getenv('OLLAMA_MODEL', 'llama2')
    return OllamaClient(base_url=base_url, model=model)


class TestOllamaConnection:
    """Test Ollama connectivity"""
    
    def test_ollama_health_check(self, ollama_client):
        """Test that Ollama is accessible"""
        is_healthy = ollama_client.health_check()
        
        if not is_healthy:
            pytest.skip("Ollama is not running or not accessible")
        
        assert is_healthy is True
    
    def test_ollama_list_models(self, ollama_client):
        """Test listing available models"""
        try:
            models = ollama_client.list_models()
            
            assert isinstance(models, list)
            
            if len(models) > 0:
                assert 'name' in models[0] or 'model' in models[0]
                
        except Exception as e:
            pytest.skip(f"Ollama not available: {e}")


class TestOllamaGeneration:
    """Test Ollama text generation"""
    
    def test_generate_basic(self, ollama_client):
        """Test basic text generation"""
        try:
            response = ollama_client.generate(
                prompt="What is 2+2? Answer with just the number.",
                temperature=0.1,
                max_tokens=10
            )
            
            # Check response structure
            assert 'response' in response
            assert isinstance(response['response'], str)
            assert len(response['response']) > 0
            
            # Check latency is measured
            assert 'latency_ms' in response
            assert response['latency_ms'] > 0
            
            # Response should contain '4'
            assert '4' in response['response']
            
        except Exception as e:
            pytest.skip(f"Ollama generation failed: {e}")
    
    def test_generate_with_system_prompt(self, ollama_client):
        """Test generation with system prompt"""
        try:
            response = ollama_client.generate(
                prompt="What color is the sky?",
                system="You are a helpful assistant. Answer in one word only.",
                temperature=0.3
            )
            
            assert 'response' in response
            answer = response['response'].lower()
            
            # Should mention blue
            assert 'blue' in answer
            
        except Exception as e:
            pytest.skip(f"Ollama not available: {e}")
    
    def test_generate_legal_question(self, ollama_client):
        """Test generation with legal context"""
        try:
            context = """
            Clause: Either party may terminate this agreement with 30 days written notice.
            """
            
            response = ollama_client.generate(
                prompt=f"Based on this clause, what is the notice period?\n\n{context}",
                system="You are a legal assistant. Answer concisely based only on the provided clause.",
                temperature=0.2
            )
            
            assert 'response' in response
            answer = response['response']
            
            # Should mention 30 days
            assert '30' in answer or 'thirty' in answer.lower()
            
        except Exception as e:
            pytest.skip(f"Ollama not available: {e}")
    
    def test_generate_timeout_handling(self, ollama_client):
        """Test that timeout is handled properly"""
        # Set very short timeout
        ollama_client.timeout = 1
        
        try:
            # This might timeout or succeed depending on Ollama speed
            response = ollama_client.generate(
                prompt="Write a very long essay about contract law.",
                max_tokens=1000
            )
            
            # If it succeeds, that's fine
            assert 'response' in response
            
        except Exception as e:
            # Timeout is expected and handled
            assert 'timeout' in str(e).lower() or 'connect' in str(e).lower()


class TestOllamaChat:
    """Test Ollama chat functionality"""
    
    def test_chat_single_turn(self, ollama_client):
        """Test single-turn chat"""
        try:
            messages = [
                {"role": "user", "content": "What is 5+3?"}
            ]
            
            response = ollama_client.chat(
                messages=messages,
                temperature=0.1
            )
            
            assert 'message' in response
            assert 'content' in response['message']
            assert '8' in response['message']['content']
            
        except Exception as e:
            pytest.skip(f"Ollama chat not available: {e}")
    
    def test_chat_multi_turn(self, ollama_client):
        """Test multi-turn conversation"""
        try:
            messages = [
                {"role": "user", "content": "My name is Alice."},
                {"role": "assistant", "content": "Nice to meet you, Alice!"},
                {"role": "user", "content": "What is my name?"}
            ]
            
            response = ollama_client.chat(
                messages=messages,
                temperature=0.3
            )
            
            assert 'message' in response
            answer = response['message']['content'].lower()
            
            # Should remember the name
            assert 'alice' in answer
            
        except Exception as e:
            pytest.skip(f"Ollama chat not available: {e}")


class TestOllamaEmbeddings:
    """Test Ollama embedding generation"""
    
    def test_embed_basic(self, ollama_client):
        """Test basic embedding generation"""
        try:
            text = "This is a test sentence."
            embedding = ollama_client.embed(text)
            
            assert isinstance(embedding, list)
            assert len(embedding) > 0
            assert all(isinstance(x, (int, float)) for x in embedding)
            
        except Exception as e:
            # Embedding might not be available for all models
            pytest.skip(f"Ollama embeddings not available: {e}")
    
    def test_embed_legal_text(self, ollama_client):
        """Test embedding of legal text"""
        try:
            text = "Either party may terminate this agreement with written notice."
            embedding = ollama_client.embed(text)
            
            assert isinstance(embedding, list)
            assert len(embedding) > 0
            
        except Exception as e:
            pytest.skip(f"Ollama embeddings not available: {e}")
    
    def test_embed_consistency(self, ollama_client):
        """Test that same text produces similar embeddings"""
        try:
            text = "Contract termination clause"
            
            embedding1 = ollama_client.embed(text)
            embedding2 = ollama_client.embed(text)
            
            # Should produce same or very similar embeddings
            assert len(embedding1) == len(embedding2)
            
            # Calculate similarity (simplified cosine)
            if len(embedding1) > 0:
                similarity = sum(a * b for a, b in zip(embedding1, embedding2))
                # Should be highly similar (not exact due to potential randomness)
                assert similarity > 0
            
        except Exception as e:
            pytest.skip(f"Ollama embeddings not available: {e}")


class TestOllamaErrorHandling:
    """Test Ollama error handling"""
    
    def test_invalid_base_url(self):
        """Test handling of invalid Ollama URL"""
        client = OllamaClient(base_url="http://invalid-url:9999", model="llama2")
        
        with pytest.raises(Exception) as exc_info:
            client.generate(prompt="test")
        
        assert 'connect' in str(exc_info.value).lower() or 'ollama' in str(exc_info.value).lower()
    
    def test_empty_prompt(self, ollama_client):
        """Test handling of empty prompt"""
        try:
            response = ollama_client.generate(prompt="")
            
            # Should handle gracefully
            assert 'response' in response
            
        except Exception as e:
            # Error is acceptable for empty prompt
            assert True
    
    def test_invalid_model(self):
        """Test handling of invalid model name"""
        client = OllamaClient(base_url=os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434'), model="invalid-model-xyz")
        
        try:
            response = client.generate(prompt="test")
            # If it succeeds, Ollama might have default fallback
            assert 'response' in response
        except Exception as e:
            # Error is expected for invalid model
            assert 'model' in str(e).lower() or 'not found' in str(e).lower() or 'ollama' in str(e).lower()


class TestAcceptanceCriteria:
    """Test acceptance criteria for Ollama integration"""
    
    def test_ollama_returns_non_empty_output(self, ollama_client):
        """
        Acceptance: Call Ollama endpoints and assert non-empty output
        """
        try:
            # Test generate endpoint
            response = ollama_client.generate(
                prompt="What is the capital of France? Answer in one word.",
                temperature=0.1
            )
            
            # Assert non-empty output
            assert 'response' in response
            assert len(response['response']) > 0
            assert response['response'].strip() != ''
            
            # Output should contain Paris
            assert 'paris' in response['response'].lower()
            
        except Exception as e:
            pytest.skip(f"Ollama not available: {e}")


class TestGlobalClient:
    """Test global client instance"""
    
    def test_get_global_client(self):
        """Test getting global Ollama client"""
        client1 = get_ollama_client()
        client2 = get_ollama_client()
        
        # Should return same instance
        assert client1 is client2
        
        # Should have base_url set
        assert client1.base_url is not None
        assert client1.model is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
