from typing import List, Dict, Optional
from abc import ABC, abstractmethod
import random
import os
import time
from app.core.config import settings

try:
    from llama_cpp import Llama
    HAS_LLAMA = True
except ImportError:
    HAS_LLAMA = False

class BaseLLM(ABC):
    @abstractmethod
    def stream(self, system_prompt: str, user_prompt: str, temperature: float = 0.2):
        """
        Yields tokens for streaming response.
        """
        pass

class MockLLM(BaseLLM):
    """
    Mock LLM fallback. Only allowed if DEV_MODE=True.
    """
    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        # Reusing stream for generate to avoid duplication
        return "".join(self.stream(system_prompt, user_prompt, temperature))

    def stream(self, system_prompt: str, user_prompt: str, temperature: float = 0.2):
        if not settings.DEV_MODE:
             # Fail loudly in production if falling back to Mock
             raise RuntimeError("MockLLM called but DEV_MODE is False. Model file missing or load failed.")
             
        role = "Unknown"
        if "Marketing" in system_prompt:
            role = "Marketing Head"
        elif "Finance" in system_prompt:
            role = "Finance Head"
        elif "Product" in system_prompt:
            role = "Product Head"
        elif "Legal" in system_prompt:
            role = "Legal Head"
        elif "CEO" in system_prompt:
            role = "CEO"

        mock_response = f"""
{{
  "position": "Proceed with caution",
  "arguments": ["Strong indicators of success", "Risks exist"],
  "evidence": ["Context mentions {role}"],
  "confidence": 0.85
}}
"""
        # Simulate typing delay
        for char in mock_response:
            time.sleep(0.01) 
            yield char

class LocalLLM(BaseLLM):
    """
    Actual Local LLM implementation using llama-cpp-python.
    Strictly enforce Phase A requirements.
    """
    def __init__(self, model_path: str = None):
        if model_path is None:
            model_path = settings.MODEL_PATH
            
        self.model_path = model_path
        self.llm = None
        
        # Hard Requirement 1.3: Fail Loudly
        if not os.path.exists(model_path):
            if settings.DEV_MODE:
                print(f"Warning: Model not found at {model_path}. Fallback to Mock (DEV_MODE).")
                return 
            else:
                raise FileNotFoundError(f"CRITICAL: Model not found at {model_path} and DEV_MODE=False.")

        if not HAS_LLAMA:
             if settings.DEV_MODE:
                 print("Warning: llama-cpp-python not installed. Fallback to Mock (DEV_MODE).")
                 return
             else:
                 raise ImportError("CRITICAL: llama-cpp-python missing and DEV_MODE=False.")

        print(f"Loading Local LLM from {model_path}...")
        try:
            # Seed can be fixed here if needed, e.g. seed=42
            self.llm = Llama(
                model_path=model_path,
                n_ctx=2048, # Reduced to prevent OOM
                n_gpu_layers=-1, # GPU Acceleration: ALL layers
                verbose=False,
                seed=42
            )
        except Exception as e:
            if settings.DEV_MODE:
                print(f"Failed to load model: {e}")
            else:
                raise RuntimeError(f"CRITICAL: Model load failed: {e}")

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        # Simple wrapper around stream
        return "".join(self.stream(system_prompt, user_prompt, temperature))
    
    def stream(self, system_prompt: str, user_prompt: str, temperature: float = 0.2):
        if not self.llm:
            for token in MockLLM().stream(system_prompt, user_prompt, temperature):
                yield token
            return

        # Requirement 1.2: Hard Config
        full_prompt = f"<s>[INST] <<SYS>>\n{system_prompt}\n<</SYS>>\n\n{user_prompt} [/INST]"
        
        start_time = time.time()
        
        stream_out = self.llm(
            full_prompt,
            max_tokens=1000, # Increased to prevent truncated JSON
            temperature=temperature, # Default 0.2
            top_p=0.9,
            stop=["</s>", "[INST]"],
            echo=False,
            stream=True 
        )
        
        tokens_out_count = 0
        for output in stream_out:
            token = output["choices"][0]["text"]
            tokens_out_count += 1
            yield token
        
        duration = time.time() - start_time
        print(f"[LLM LOG] Latency: {duration:.2f}s | Out: {tokens_out_count} tokens | Temp: {temperature}")

_llm_instance = None

def get_llm() -> BaseLLM:
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LocalLLM()
    return _llm_instance
