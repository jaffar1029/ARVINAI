"""
LLM service with Gemini and Groq fallback, caching, and throttling.
"""

import asyncio
import hashlib
from datetime import datetime
from typing import Optional

import google.generativeai as genai
from groq import Groq
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.config import settings
from app.redis_client import rate_limiter, cache
from app.utils.logger import logger

# Initialize Groq client
groq_client = Groq(api_key=settings.GROQ_API_KEY)

class LLMService:
    """LLM service with rate limiting, caching, and fallback."""

    def __init__(self):
        self.groq_model = settings.GROQ_MODEL
        
        # Collect all available Gemini keys
        self.gemini_keys = [settings.GEMINI_API_KEY]
        if settings.GEMINI_API_KEY_2:
            self.gemini_keys.append(settings.GEMINI_API_KEY_2)
        if settings.GEMINI_API_KEY_3:
            self.gemini_keys.append(settings.GEMINI_API_KEY_3)
            
        # Collect models
        self.gemini_models = [settings.GEMINI_MODEL]
        if settings.GEMINI_MODEL_FALLBACK:
            if "," in settings.GEMINI_MODEL_FALLBACK:
                self.gemini_models.extend(
                    [m.strip() for m in settings.GEMINI_MODEL_FALLBACK.split(",")]
                )
            else:
                self.gemini_models.append(settings.GEMINI_MODEL_FALLBACK)

        # Throttling lock (1 request at a time)
        self._lock = asyncio.Lock()
        
        # Usage stats
        self._usage_stats = {
            "gemini_calls": 0,
            "groq_calls": 0,
            "cache_hits": 0,
            "errors": 0,
            "last_reset": datetime.now()
        }

    def _update_stats(self, key: str):
        """Update usage statistics."""
        now = datetime.now()
        if now.day != self._usage_stats["last_reset"].day:
            self._usage_stats = {
                "gemini_calls": 0,
                "groq_calls": 0,
                "cache_hits": 0,
                "errors": 0,
                "last_reset": now
            }
        self._usage_stats[key] += 1
        
        # Log every 10 calls
        total = self._usage_stats["gemini_calls"] + self._usage_stats["groq_calls"]
        if total > 0 and total % 10 == 0:
            logger.info(f"LLM Usage Today: {self._usage_stats}")

    def _get_cache_key(self, prompt: str, model: str) -> str:
        """Generate a cache key for the prompt."""
        hash_obj = hashlib.md5(f"{model}:{prompt}".encode())
        return f"llm_cache:{hash_obj.hexdigest()}"

    @retry(
        stop=stop_after_attempt(3), 
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception), # We handle specific 429s inside
        reraise=True
    )
    async def generate_text(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
        use_groq: bool = False,
        cache_key: Optional[str] = None,
        ttl: int = 86400 # 24 hours default
    ) -> str:
        """
        Generate text using Gemini (primary) or Groq (fallback).
        """
        # 1. Check Cache
        final_cache_key = cache_key or self._get_cache_key(prompt, "llm")
        cached_response = cache.get(final_cache_key)
        if cached_response:
            self._update_stats("cache_hits")
            return cached_response

        # 2. Throttling
        async with self._lock:
            try:
                # Try Gemini first if not forcing Groq
                if not use_groq:
                    try:
                        logger.info("Using Gemini API")
                        response = await self._generate_with_gemini(prompt, temperature)
                        self._update_stats("gemini_calls")
                        
                        # Cache success
                        cache.set(final_cache_key, response, ttl=ttl)
                        return response
                        
                    except Exception as gemini_error:
                        error_str = str(gemini_error).lower()
                        if "429" in error_str or "quota" in error_str or "exhausted" in error_str:
                            logger.warning(f"Gemini Quota Exceeded: {gemini_error}. Switching to Groq.")
                            use_groq = True
                        else:
                            logger.warning(f"Gemini API error: {gemini_error}, falling back to Groq")
                            use_groq = True

                # Use Groq as fallback
                if use_groq:
                    if rate_limiter.check_limit("groq_api", settings.GROQ_RPM, 60):
                        logger.info("Using Groq API")
                        response = await self._generate_with_groq(
                            prompt, max_tokens, temperature
                        )
                        self._update_stats("groq_calls")
                        
                        # Cache success
                        cache.set(final_cache_key, response, ttl=ttl)
                        return response
                    else:
                        raise Exception("Both Gemini and Groq rate limits reached")

            except Exception as e:
                self._update_stats("errors")
                logger.error(f"LLM generation error: {e}")
                raise

    async def _generate_with_gemini(self, prompt: str, temperature: float) -> str:
        """Generate text with Gemini using key/model rotation."""
        last_error = None
        
        # Try each model
        for model_name in self.gemini_models:
            # Try each key
            for api_key in self.gemini_keys:
                try:
                    # Configure with current key
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel(model_name)
                    
                    response = await model.generate_content_async(
                        prompt,
                        generation_config=genai.types.GenerationConfig(
                            temperature=temperature,
                            max_output_tokens=2048,
                        ),
                    )
                    return response.text
                except Exception as e:
                    # If it's a quota error, don't try other keys/models blindly if we want to fail fast to Groq
                    # But here we assume other keys might have quota.
                    # If all fail, the outer loop catches it.
                    last_error = e
                    continue 
        
        raise last_error or Exception("All Gemini keys/models failed")

    async def _generate_with_groq(
        self, prompt: str, max_tokens: int, temperature: float
    ) -> str:
        """Generate text with Groq."""
        try:
            chat_completion = await asyncio.to_thread(
                groq_client.chat.completions.create,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=self.groq_model,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise

    async def generate_json(self, prompt: str, use_groq: bool = False, cache_key: Optional[str] = None) -> dict:
        """Generate structured JSON response."""
        json_prompt = f"{prompt}\n\nRespond with ONLY valid JSON, no additional text. Do not use Markdown code blocks."
        
        # Use a specific cache key for JSON if provided, else derive
        final_key = cache_key or self._get_cache_key(json_prompt, "json")
        
        response = await self.generate_text(json_prompt, use_groq=use_groq, cache_key=final_key)

        import json
        import re
        try:
            import json_repair
        except ImportError:
            json_repair = None

        def clean_and_parse(text):
            # Remove markdown code blocks if present
            text = re.sub(r"```json\s*", "", text)
            text = re.sub(r"```\s*", "", text)
            text = text.strip()
            
            # Determine if we are looking for an object or array
            start_char = "{"
            end_char = "}"
            if text.startswith("["):
                start_char = "["
                end_char = "]"
            
            # Find the first start_char and last end_char
            start_idx = text.find(start_char)
            end_idx = text.rfind(end_char) + 1
            
            if start_idx != -1 and end_idx > start_idx:
                text = text[start_idx:end_idx]
            
            if json_repair:
                try:
                    return json_repair.repair_json(text, return_objects=True)
                except Exception:
                    # Fallback to standard json load if repair fails (unlikely but safe)
                    return json.loads(text)
            else:
                return json.loads(text)

        try:
            return clean_and_parse(response)
        except Exception as e:
            logger.warning(f"JSON parse error: {e}. Attempting repair.")
            try:
                # Simplified repair prompt
                repair_prompt = f"""Fix this invalid JSON. Return ONLY the corrected JSON data.
                
{response}"""
                # Don't cache repair attempts usually, or cache them separately
                fixed_response = await self.generate_text(repair_prompt, use_groq=use_groq)
                return clean_and_parse(fixed_response)
            except Exception as repair_error:
                logger.error(f"JSON repair failed: {repair_error}")
                raise e


# Export singleton instance
llm_service = LLMService()
