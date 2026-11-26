import logging
from typing import List, Dict, Any
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class ReadingResourceService:
    async def generate_reading_resources(self, skill: str, count: int = 3) -> List[Dict[str, Any]]:
        """
        Generates reading resources (articles, docs, tutorials) for a given skill using LLM.
        """
        logger.info(f"Generating reading resources for skill: {skill}")
        
        prompt = f"""
        Find {count} high-quality, free reading resources (articles, official documentation, or tutorials) for learning "{skill}".
        
        Prioritize:
        1. Official documentation (e.g., Python docs, React docs, AWS docs)
        2. High-quality tutorials (e.g., Real Python, FreeCodeCamp, CSS-Tricks)
        3. Reputable technical blogs (e.g., Medium, Dev.to, Engineering blogs)
        
        Return ONLY a JSON array with objects containing:
        - title: string (Clear, descriptive title)
        - url: string (Must be a valid, accessible URL)
        - description: string (1-2 sentence summary of what the reader will learn)
        - type: "article" | "documentation" | "pdf" | "tutorial"
        - estimated_read_time_minutes: number (integer estimate)
        - provider: string (e.g., "Real Python", "Official Docs", "Medium")
        
        Ensure the URLs are real and likely to exist. Do not hallucinate fake URLs on real domains.
        """
        
        try:
            resources = await llm_service.generate_json(prompt)
            
            if not isinstance(resources, list):
                logger.warning(f"LLM returned non-list for reading resources: {resources}")
                # Try to wrap in list if it's a single object
                if isinstance(resources, dict):
                    resources = [resources]
                else:
                    return []
                
            # Basic validation and cleanup
            valid_resources = []
            for res in resources:
                if not res.get('url') or not res.get('title'):
                    continue
                    
                # Normalize type
                r_type = res.get('type', 'article').lower()
                if r_type not in ['article', 'documentation', 'pdf', 'tutorial']:
                    r_type = 'article'
                res['type'] = r_type
                
                # Ensure provider
                if not res.get('provider'):
                    from urllib.parse import urlparse
                    try:
                        domain = urlparse(res['url']).netloc
                        res['provider'] = domain.replace('www.', '')
                    except:
                        res['provider'] = 'Web'
                        
                valid_resources.append(res)
                
            return valid_resources
            
        except Exception as e:
            logger.error(f"Error generating reading resources for {skill}: {e}")
            return []

reading_resource_service = ReadingResourceService()
