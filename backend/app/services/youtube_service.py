"""
Advanced YouTube Service for curating high-quality educational content.
"""

import asyncio
from datetime import datetime, timedelta
import json
from typing import List, Dict, Any

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.config import settings
from app.redis_client import cache
from app.services.llm_service import llm_service
from app.utils.logger import logger
from app.models.learning_module import SkillResource

class YouTubeService:
    def __init__(self):
        self.youtube = build("youtube", "v3", developerKey=settings.YOUTUBE_API_KEY)

    async def search_and_rank_videos(self, skill_name: str, limit: int = 15) -> List[Dict[str, Any]]:
        """
        Search, filter, and rank videos for a given skill.
        Returns a list of video dictionaries ready for DB insertion.
        """
        cache_key = f"yt_search_v2:{skill_name}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        # 1. Search Candidates
        candidates = await self._search_candidates(skill_name)
        if not candidates:
            return []

        # 2. Fetch Details (Statistics, ContentDetails)
        video_details = await self._fetch_video_details([c['id']['videoId'] for c in candidates])
        
        # 3. Filter & Score
        scored_videos = []
        for vid in video_details:
            score_data = await self._calculate_score(vid, skill_name)
            if score_data['score'] > 0.4: # Minimum quality threshold
                vid['custom_score'] = score_data['score']
                vid['educational_value'] = score_data['educational_value']
                scored_videos.append(vid)

        # 4. Sort by Score
        scored_videos.sort(key=lambda x: x['custom_score'], reverse=True)
        
        # 5. Format for Output
        results = scored_videos[:limit]
        
        # Cache results
        cache.set(cache_key, results, ttl=86400) # 24 hours
        
        return results

    async def _search_candidates(self, skill_name: str) -> List[Dict]:
        """Search for recent, relevant videos."""
        queries = [
            f"{skill_name} tutorial",
            f"{skill_name} crash course",
            f"learn {skill_name} full course"
        ]
        
        candidates = []
        seen_ids = set()
        
        # 3 years ago
        published_after = (datetime.utcnow() - timedelta(days=365*3)).isoformat("T") + "Z"

        for q in queries:
            try:
                res = self.youtube.search().list(
                    q=q,
                    part="id,snippet",
                    type="video",
                    videoDuration="medium", # 4-20 mins (we'll also check long later)
                    order="relevance",
                    publishedAfter=published_after,
                    maxResults=20
                ).execute()
                
                for item in res.get('items', []):
                    vid = item['id']['videoId']
                    if vid not in seen_ids:
                        candidates.append(item)
                        seen_ids.add(vid)
                        
                # Also search for long videos (deep dives)
                res_long = self.youtube.search().list(
                    q=q,
                    part="id,snippet",
                    type="video",
                    videoDuration="long", # > 20 mins
                    order="relevance",
                    publishedAfter=published_after,
                    maxResults=10
                ).execute()
                
                for item in res_long.get('items', []):
                    vid = item['id']['videoId']
                    if vid not in seen_ids:
                        candidates.append(item)
                        seen_ids.add(vid)

            except HttpError as e:
                logger.error(f"YouTube Search Error: {e}")
                continue
                
        return candidates

    async def _fetch_video_details(self, video_ids: List[str]) -> List[Dict]:
        """Get full details for a list of video IDs."""
        if not video_ids:
            return []
            
        all_details = []
        # Process in chunks of 50
        for i in range(0, len(video_ids), 50):
            chunk = video_ids[i:i+50]
            try:
                res = self.youtube.videos().list(
                    id=",".join(chunk),
                    part="snippet,contentDetails,statistics"
                ).execute()
                all_details.extend(res.get('items', []))
            except HttpError as e:
                logger.error(f"YouTube Details Error: {e}")
                
        return all_details

    async def _calculate_score(self, video: Dict, skill_name: str) -> Dict:
        """
        Compute a composite score for the video.
        """
        stats = video.get('statistics', {})
        snippet = video.get('snippet', {})
        content = video.get('contentDetails', {})
        
        view_count = int(stats.get('viewCount', 0))
        like_count = int(stats.get('likeCount', 0))
        comment_count = int(stats.get('commentCount', 0))
        
        # 1. Basic Filters
        if view_count < 5000: # Minimum views
            return {'score': 0, 'educational_value': 0}
            
        duration_iso = content.get('duration', 'PT0S')
        duration_sec = self._parse_duration(duration_iso)
        
        if duration_sec < 300: # Too short (< 5 mins)
            return {'score': 0, 'educational_value': 0}
            
        # 2. Normalized Signals
        
        # Recency (0-1): Newer is better
        pub_date = datetime.fromisoformat(snippet['publishedAt'].replace('Z', '+00:00'))
        days_old = (datetime.now(pub_date.tzinfo) - pub_date).days
        recency_score = max(0, 1 - (days_old / (365 * 3)))
        
        # Engagement (0-1): Likes/Views ratio
        engagement_ratio = (like_count / view_count) if view_count > 0 else 0
        engagement_score = min(engagement_ratio * 20, 1.0) # Normalize (5% likes is great)
        
        # Views (0-1): Log scale
        import math
        views_score = min(math.log10(view_count) / 7, 1.0) # 10M views = 1.0
        
        # 3. LLM Educational Value (The most important part)
        # We cache this specifically to save tokens
        llm_cache_key = f"llm_score:{video['id']}"
        educational_value = cache.get(llm_cache_key)
        
        if educational_value is None:
            educational_value = await self._get_llm_educational_score(
                title=snippet['title'],
                description=snippet['description'],
                skill_name=skill_name
            )
            cache.set(llm_cache_key, educational_value, ttl=604800 * 2) # 2 weeks

        # 4. Final Weighted Score
        # Weights: Edu(0.5) + Eng(0.15) + Views(0.15) + Recency(0.2)
        final_score = (
            (educational_value * 0.50) +
            (engagement_score * 0.15) +
            (views_score * 0.15) +
            (recency_score * 0.20)
        )
        
        return {
            'score': final_score,
            'educational_value': educational_value
        }

    async def _get_llm_educational_score(self, title: str, description: str, skill_name: str) -> float:
        """Ask LLM to rate the educational relevance."""
        try:
            prompt = f"""Rate the educational value of this video for learning "{skill_name}" on a scale of 0.0 to 1.0.
            
Video Title: {title}
Description: {description[:500]}...

Criteria:
- 1.0: Comprehensive tutorial, official documentation, or high-quality course.
- 0.5: General overview, news, or loosely related.
- 0.0: Clickbait, entertainment, or irrelevant.

Return ONLY the number (e.g., 0.85)."""

            # Use a cheaper/faster model if available, or the standard one
            response = await llm_service.generate_text(prompt)
            import re
            match = re.search(r"0\.\d+|1\.0|0|1", response)
            if match:
                return float(match.group())
            return 0.5
        except Exception as e:
            logger.error(f"LLM Scoring Error: {e}")
            return 0.5

    def _parse_duration(self, iso_duration: str) -> int:
        """Parse ISO 8601 duration to seconds."""
        import re
        pattern = r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?"
        match = re.match(pattern, iso_duration)
        if not match:
            return 0
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)
        return hours * 3600 + minutes * 60 + seconds

youtube_service = YouTubeService()
