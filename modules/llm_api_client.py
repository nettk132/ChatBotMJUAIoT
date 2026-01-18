"""
CSMJU Robot - Remote LLM API Client
รองรับ Google Gemini และ OpenAI GPT

ใช้งาน:
    from modules.llm_api_client import RemoteLLMClient
    client = RemoteLLMClient(provider="gemini")
    response = client.chat("สวัสดี")
"""

import json
import random
from pathlib import Path

# Try to import API libraries
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

import config
from utils.logger import get_llm_logger

logger = get_llm_logger()


class RemoteLLMClient:
    """Remote LLM Client supporting Gemini and OpenAI"""
    
    def __init__(self, provider: str = None):
        """
        Initialize remote LLM client
        
        Args:
            provider: "gemini" or "openai" (default from config)
        """
        self.provider = provider or config.LLM_PROVIDER
        self.conversation_history = []
        self.system_prompt = config.SYSTEM_PROMPT
        self.fallback_messages = self._load_fallback_messages()
        
        self._init_client()
    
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
    
    def _init_client(self):
        """Initialize the API client based on provider"""
        if self.provider == "gemini":
            if not GEMINI_AVAILABLE:
                raise RuntimeError("google-generativeai not installed. Run: pip install google-generativeai")
            if not config.GEMINI_API_KEY:
                raise RuntimeError("GEMINI_API_KEY not set. Set via environment variable.")
            
            genai.configure(api_key=config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(
                model_name=config.GEMINI_MODEL,
                system_instruction=self.system_prompt
            )
            self.chat_session = self.model.start_chat(history=[])
            logger.info(f"Initialized Gemini client with model: {config.GEMINI_MODEL}")
            
        elif self.provider == "openai":
            if not OPENAI_AVAILABLE:
                raise RuntimeError("openai not installed. Run: pip install openai")
            if not config.OPENAI_API_KEY:
                raise RuntimeError("OPENAI_API_KEY not set. Set via environment variable.")
            
            self.client = OpenAI(api_key=config.OPENAI_API_KEY)
            self.model_name = config.OPENAI_MODEL
            logger.info(f"Initialized OpenAI client with model: {config.OPENAI_MODEL}")
        
        else:
            raise ValueError(f"Unknown provider: {self.provider}. Use 'gemini' or 'openai'")
    
    def chat(self, user_message: str) -> str:
        """
        Send message to LLM and get response
        
        Args:
            user_message: User's message
            
        Returns:
            LLM response text or fallback message on error
        """
        if not user_message:
            return ""
        
        logger.info(f"Sending: {user_message[:50]}...")
        
        # Add to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        try:
            if self.provider == "gemini":
                response = self._chat_gemini(user_message)
            else:
                response = self._chat_openai(user_message)
            
            # Add response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            logger.info(f"Response: {response[:100]}...")
            return response
            
        except TimeoutError:
            logger.error("API timeout")
            return self._get_fallback("timeout_messages")
            
        except ConnectionError:
            logger.error("Connection error")
            return self._get_fallback("connection_error")
            
        except Exception as e:
            logger.error(f"API error: {e}")
            return self._get_fallback("fallback_responses")
    
    def _chat_gemini(self, message: str) -> str:
        """Chat using Google Gemini"""
        response = self.chat_session.send_message(message)
        return response.text
    
    def _chat_openai(self, message: str) -> str:
        """Chat using OpenAI"""
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Add conversation history
        for msg in self.conversation_history:
            messages.append(msg)
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        if self.provider == "gemini":
            self.chat_session = self.model.start_chat(history=[])
        logger.info("Conversation history cleared")


# =========================
# Test Mode
# =========================
if __name__ == "__main__":
    print("=" * 50)
    print("Testing Remote LLM API Client")
    print("=" * 50)
    
    # Check which provider is configured
    print(f"\nProvider: {config.LLM_PROVIDER}")
    
    if config.LLM_PROVIDER == "gemini" and not config.GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY not set!")
        print("Set it: set GEMINI_API_KEY=your_key")
        exit(1)
    
    if config.LLM_PROVIDER == "openai" and not config.OPENAI_API_KEY:
        print("ERROR: OPENAI_API_KEY not set!")
        print("Set it: set OPENAI_API_KEY=your_key")
        exit(1)
    
    try:
        client = RemoteLLMClient()
        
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
