
from abc import ABC, abstractmethod
import os
from google  import genai
import openai
import anthropic
from dotenv import load_dotenv
import time
from tenacity import retry, stop_after_attempt, wait_exponential
load_dotenv

# 1. The Contract (The Interface)
class BaseProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """All providers must implement this method"""
        pass
    def generate_stream(self, prompt: str):
          """Yields chunks of text as they arrive"""
    pass

       

# 2. The Gemini Implementation
class GeminiProvider(BaseProvider):
    def __init__(self, model_id="gemini-2.5-flash-lite"):
        self.client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
        self.model_id = model_id

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt
        )
        return response.text
    def generate_stream(self, prompt: str, delay: float = 0.01):
       
        for chunk in self.client.models.generate_content_stream(
            model=self.model_id,
            contents=prompt
        ):
            if chunk.text:
                for char in chunk.text:
                    yield char
                 
                    time.sleep(delay)
    
    



# 3. OpenAI Implementation
class OpenAIProvider(BaseProvider):
    def __init__(self, model_id="gpt-4o-mini"):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model_id = model_id


    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model_id,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    def generate_stream(self, prompt: str, delay: float = 0.01):
       
        for chunk in self.client.models.generate_content_stream(
            model=self.model_id,
            contents=prompt
        ):
            if chunk.text:
                for char in chunk.text:
                    yield char
                 
                    time.sleep(delay)

    
 # 4. Anthropic Implementation
class AnthropicProvider(BaseProvider):
    def __init__(self, model_id="claude-3-haiku-20240307"):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model_id = model_id


    def generate(self, prompt: str) -> str:
        message = self.client.messages.create(
            model=self.model_id,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    def generate_stream(self, prompt: str, delay: float = 0.01):
       
        for chunk in self.client.models.generate_content_stream(
            model=self.model_id,
            contents=prompt
        ):
            if chunk.text:
                for char in chunk.text:
                    yield char
                 
                    time.sleep(delay)




# 5. THE FACTORY (Ensure this is at the bottom, not indented)
class LLMFactory:
    @staticmethod
    def get_provider(provider_type: str) -> BaseProvider:
        if provider_type == "gemini":
            return GeminiProvider()
        elif provider_type == "openai":
            return OpenAIProvider()
        elif provider_type == "anthropic":
            return AnthropicProvider()
        else:
            raise ValueError(f"Provider {provider_type} not supported.")


