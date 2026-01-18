"""
CSMJU Robot - LLM Client Module (Unified)
รองรับทั้ง Local (Ollama) และ Remote (Gemini/OpenAI)
เลือก provider ผ่าน config.LLM_PROVIDER
"""

import json
import random
from pathlib import Path

import config
from utils.logger import get_llm_logger

logger = get_llm_logger()


class LLMClient:
    """
    Unified LLM Client - Auto-selects provider based on config
    
    Supports:
    - ollama: Local LLM via Ollama
    - gemini: Google Gemini API
    - openai: OpenAI GPT API
    """
    
    def __init__(self, model: str = None, system_prompt: str = None):
        """
        Initialize LLM client based on LLM_PROVIDER config
        
        Args:
            model: Model name (default from config based on provider)
            system_prompt: System prompt for the model
        """
        self.provider = config.LLM_PROVIDER
        self.system_prompt = system_prompt or config.SYSTEM_PROMPT
        self.conversation_history = []
        self.fallback_messages = self._load_fallback_messages()
        
        logger.info(f"LLM Provider: {self.provider}")
        
        # Initialize based on provider
        if self.provider == "ollama":
            self._init_ollama(model)
        elif self.provider in ["gemini", "openai"]:
            self._init_remote(model)
        else:
            raise ValueError(f"Unknown LLM_PROVIDER: {self.provider}")
    
    def _load_fallback_messages(self) -> dict:
        """Load fallback messages from JSON"""
        try:
            path = Path("assets/greeting_messages.json")
            if path.exists():
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {
            "fallback_responses": ["ขออภัยครับ ระบบมีปัญหา กรุณาลองใหม่ครับ"],
            "connection_error": ["เชื่อมต่อไม่ได้ครับ"],
            "timeout_messages": ["ใช้เวลานานเกินไปครับ"]
        }
    
    def _get_fallback(self, category: str = "fallback_responses") -> str:
        """Get a random fallback message"""
        messages = self.fallback_messages.get(category, 
                   self.fallback_messages.get("fallback_responses", ["ขออภัยครับ"]))
        return random.choice(messages)
    
    def _init_ollama(self, model: str = None):
        """Initialize Ollama client"""
        import ollama
        self.model = model or config.OLLAMA_MODEL
        
        logger.info(f"Using Ollama model: {self.model}")
        logger.info(f"Ollama host: {config.OLLAMA_HOST}")
        
        # Test connection
        try:
            ollama.list()
            logger.info("Connected to Ollama!")
        except Exception as e:
            logger.warning(f"Cannot connect to Ollama: {e}")
            logger.warning("Make sure Ollama is running: ollama serve")
    
    def _init_remote(self, model: str = None):
        """Initialize remote API client (Gemini or OpenAI)"""
        if self.provider == "gemini":
            try:
                import google.generativeai as genai
                
                if not config.GEMINI_API_KEY:
                    raise RuntimeError("GEMINI_API_KEY not set")
                
                genai.configure(api_key=config.GEMINI_API_KEY)
                self.model = model or config.GEMINI_MODEL
                self.gemini_model = genai.GenerativeModel(
                    model_name=self.model,
                    system_instruction=self.system_prompt
                )
                self.chat_session = self.gemini_model.start_chat(history=[])
                logger.info(f"Connected to Gemini with model: {self.model}")
                
            except ImportError:
                raise RuntimeError("google-generativeai not installed. Run: pip install google-generativeai")
        
        elif self.provider == "openai":
            try:
                from openai import OpenAI
                
                if not config.OPENAI_API_KEY:
                    raise RuntimeError("OPENAI_API_KEY not set")
                
                self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
                self.model = model or config.OPENAI_MODEL
                logger.info(f"Connected to OpenAI with model: {self.model}")
                
            except ImportError:
                raise RuntimeError("openai not installed. Run: pip install openai")
    
    def chat(self, user_message: str, stream: bool = False) -> str:
        """
        Send message to LLM and get response
        
        Args:
            user_message: User's message
            stream: Whether to stream (Ollama only)
            
        Returns:
            LLM response text or fallback message on error
        """
        if not user_message:
            return ""
        
        logger.info(f"Sending: {user_message[:50]}...")
        
        try:
            if self.provider == "ollama":
                response = self._chat_ollama(user_message, stream)
            elif self.provider == "gemini":
                response = self._chat_gemini(user_message)
            elif self.provider == "openai":
                response = self._chat_openai(user_message)
            
            logger.info(f"Response: {response[:100]}...")
            return response
            
        except TimeoutError:
            logger.error("LLM timeout")
            return self._get_fallback("timeout_messages")
            
        except ConnectionError:
            logger.error("Connection error")
            return self._get_fallback("connection_error")
            
        except Exception as e:
            logger.error(f"LLM error: {e}")
            return self._get_fallback("fallback_responses")
    
    def _chat_ollama(self, message: str, stream: bool = False) -> str:
        """Chat using local Ollama"""
        import ollama
        
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        
        # Prepare messages with system prompt
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.conversation_history
        
        # Get response from Ollama
        response = ollama.chat(
            model=self.model,
            messages=messages,
            stream=stream
        )
        
        if stream:
            full_response = ""
            for chunk in response:
                content = chunk["message"]["content"]
                full_response += content
                print(content, end="", flush=True)
            print()
            assistant_message = full_response
        else:
            assistant_message = response["message"]["content"]
        
        # Add response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        return assistant_message
    
    def _chat_gemini(self, message: str) -> str:
        """Chat using Google Gemini"""
        response = self.chat_session.send_message(message)
        
        # Add to history
        self.conversation_history.append({"role": "user", "content": message})
        self.conversation_history.append({"role": "assistant", "content": response.text})
        
        return response.text
    
    def _chat_openai(self, message: str) -> str:
        """Chat using OpenAI"""
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.conversation_history
        
        response = self.openai_client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        assistant_message = response.choices[0].message.content
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        return assistant_message
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        if self.provider == "gemini" and hasattr(self, 'gemini_model'):
            self.chat_session = self.gemini_model.start_chat(history=[])
        logger.info("Conversation history cleared")
    
    def get_greeting(self) -> str:
        """Get a greeting message from LLM"""
        return self.chat("ทักทายผู้มาเยือนหน่อย")


# =========================
# Test Mode
# =========================
if __name__ == "__main__":
    print("=" * 50)
    print("Testing LLM Client Module")
    print("=" * 50)
    print(f"\nProvider: {config.LLM_PROVIDER}")
    
    try:
        client = LLMClient()
        
        print("\nพิมพ์ข้อความเพื่อคุยกับ Robot")
        print("(พิมพ์ 'quit' เพื่อออก, 'clear' เพื่อล้างประวัติ)\n")
        
        while True:
            user_input = input("คุณ: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == "quit":
                break
            
            if user_input.lower() == "clear":
                client.clear_history()
                continue
            
            response = client.chat(user_input)
            print(f"Robot: {response}\n")
            
    except KeyboardInterrupt:
        print("\n[INFO] Test completed")
    except Exception as e:
        print(f"Error: {e}")
