"""
Service for validating URLs and content.
"""

import aiohttp
import asyncio
from app.utils.logger import logger

class ValidationService:
    """Service for validating resources."""

    async def validate_url(self, url: str, timeout: int = 5) -> bool:
        """
        Check if a URL is accessible (returns 200 OK).

        Args:
            url: The URL to check
            timeout: Timeout in seconds

        Returns:
            True if accessible, False otherwise
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        try:
            async with aiohttp.ClientSession(headers=headers) as session:
                async with session.head(url, timeout=timeout, allow_redirects=True) as response:
                    if response.status == 200:
                        return True
                    # Some sites block HEAD requests, try GET
                    if response.status == 405 or response.status == 403:
                        async with session.get(url, timeout=timeout) as get_response:
                            return get_response.status == 200
                    return False
        except Exception as e:
            logger.warning(f"URL validation failed for {url}: {e}")
            return False

    async def validate_resources(self, resources: list[dict]) -> list[dict]:
        """
        Validate a list of resources, filtering out inaccessible ones.
        
        Args:
            resources: List of dicts with 'url' key
            
        Returns:
            List of validated resources
        """
        valid_resources = []
        
        # Create tasks for all validations
        tasks = []
        for res in resources:
            url = res.get('url')
            if url:
                tasks.append(self.validate_url(url))
            else:
                tasks.append(asyncio.sleep(0, result=False)) # No URL to validate
        
        # Run validations concurrently
        results = await asyncio.gather(*tasks)
        
        for i, is_valid in enumerate(results):
            if is_valid:
                valid_resources.append(resources[i])
            else:
                logger.info(f"Removing invalid resource: {resources[i].get('title', 'Unknown')}")
                
        return valid_resources

validation_service = ValidationService()
