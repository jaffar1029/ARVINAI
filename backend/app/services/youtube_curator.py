"""
YouTube playlist curator service.
"""

from datetime import datetime, timedelta

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.config import settings
from app.redis_client import cache, rate_limiter
from app.services.llm_service import llm_service
from app.utils.logger import logger


class YouTubeCuratorService:
    """Service for curating YouTube playlists for skills."""

    def __init__(self):
        """Initialize YouTube API client."""
        self.youtube = build("youtube", "v3", developerKey=settings.YOUTUBE_API_KEY)
        self.quota_per_day = settings.YOUTUBE_DAILY_QUOTA

    def _check_quota(self) -> bool:
        """Check if YouTube API quota is available."""
        return rate_limiter.check_limit("youtube_api_daily", self.quota_per_day, 86400)

    async def curate_skill_playlist(
        self, skill_name: str, difficulty_level: str = "beginner", video_count: int = 15
    ) -> dict:
        """
        Curate a YouTube playlist for a specific skill.

        Args:
            skill_name: Name of the skill
            difficulty_level: beginner, intermediate, or advanced
            video_count: Number of videos to include

        Returns:
            Dictionary with playlist data
        """
        try:
            # Check cache first
            cache_key = f"playlist:{skill_name}:{difficulty_level}"
            cached_playlist = cache.get(cache_key)
            if cached_playlist:
                logger.info(f"Returning cached playlist for {skill_name}")
                return cached_playlist

            # Check quota
            if not self._check_quota():
                logger.error("YouTube API quota exceeded")
                raise Exception("YouTube API quota exceeded for today")

            # Search for videos
            videos = await self._search_videos(
                skill_name, difficulty_level, video_count * 2
            )

            # Rank videos with LLM
            ranked_videos = await self._rank_videos_with_llm(
                videos, skill_name, difficulty_level, video_count
            )

            # Calculate total duration
            total_duration_minutes = (
                sum(v["duration_seconds"] for v in ranked_videos) // 60
            )

            playlist_data = {
                "skill_name": skill_name,
                "difficulty_level": difficulty_level,
                "videos": ranked_videos,
                "video_count": len(ranked_videos),
                "total_duration_minutes": total_duration_minutes,
                "created_at": datetime.utcnow().isoformat(),
            }

            # Cache for 7 days
            cache.set(cache_key, playlist_data, ttl=604800)

            logger.info(
                f"Curated playlist for {skill_name} with {len(ranked_videos)} videos"
            )
            return playlist_data

        except Exception as e:
            logger.error(f"Error curating playlist for {skill_name}: {e}")
            raise

    async def _search_videos(
        self, skill_name: str, difficulty_level: str, max_results: int
    ) -> list[dict]:
        """Search for educational videos on YouTube."""
        try:
            videos = []

            # Prepare search queries
            queries = [
                f"{skill_name} tutorial {difficulty_level}",
                f"{skill_name} course {difficulty_level}",
                f"learn {skill_name} {difficulty_level}",
            ]

            # Calculate cutoff date (videos from last 3 years)
            cutoff_date = (datetime.utcnow() - timedelta(days=1095)).isoformat() + "Z"

            total_found_raw = 0
            seen_video_ids = set()

            for query in queries:
                try:
                    # Search videos
                    search_response = (
                        self.youtube.search()
                        .list(
                            q=query,
                            part="id,snippet",
                            type="video",
                            videoDuration="any",  # Filter manually later
                            videoDefinition="high",
                            order="relevance",
                            publishedAfter=cutoff_date,
                            maxResults=max_results // len(queries),
                        )
                        .execute()
                    )

                    video_ids = [
                        item["id"]["videoId"]
                        for item in search_response.get("items", [])
                        if item["id"]["videoId"] not in seen_video_ids
                    ]
                    
                    # Add new IDs to seen set
                    seen_video_ids.update(video_ids)
                    
                    total_found_raw += len(video_ids)

                    if video_ids:
                        # Get video details
                        videos_response = (
                            self.youtube.videos()
                            .list(
                                part="snippet,contentDetails,statistics",
                                id=",".join(video_ids),
                            )
                            .execute()
                        )

                        for item in videos_response.get("items", []):
                            video_data = self._parse_video_data(item)

                            # Filter: views > 1000, duration 3min-4hr
                            if (
                                video_data["view_count"] >= 1000
                                and 180 <= video_data["duration_seconds"] <= 14400
                            ):
                                videos.append(video_data)

                except HttpError as e:
                    logger.error(f"YouTube API error for query '{query}': {e}")
                    continue

            # Fallback if not enough videos found
            if len(videos) < 3:
                logger.warning(f"Only found {len(videos)} videos for {skill_name} with strict filters. Trying fallback to fill up...")
                try:
                    # Fallback 1: Relaxed query
                    fallback_query = f"{skill_name} tutorial"
                    search_response = (
                        self.youtube.search()
                        .list(
                            q=fallback_query,
                            part="id,snippet",
                            type="video",
                            maxResults=10,
                            order="relevance"
                        )
                        .execute()
                    )
                    video_ids = [item["id"]["videoId"] for item in search_response.get("items", [])]
                    
                    # Filter out already found videos
                    existing_ids = {v["video_id"] for v in videos}
                    new_ids = [vid for vid in video_ids if vid not in existing_ids]
                    
                    if new_ids:
                        videos_response = self.youtube.videos().list(
                            part="snippet,contentDetails,statistics",
                            id=",".join(new_ids)
                        ).execute()
                        for item in videos_response.get("items", []):
                            video_data = self._parse_video_data(item)
                            # Minimal filtering for fallback
                            if video_data["duration_seconds"] > 60:
                                videos.append(video_data)
                                
                    # Fallback 2: If still no videos, try just the skill name (Broadest search)
                    if not videos:
                        logger.warning(f"Still no videos for {skill_name}. Trying broadest search...")
                        broad_response = self.youtube.search().list(
                            q=skill_name,
                            part="id,snippet",
                            type="video",
                            maxResults=5,
                            order="relevance"
                        ).execute()
                        
                        broad_ids = [item["id"]["videoId"] for item in broad_response.get("items", [])]
                        new_broad_ids = [vid for vid in broad_ids if vid not in existing_ids]
                        
                        if new_broad_ids:
                            videos_response = self.youtube.videos().list(
                                part="snippet,contentDetails,statistics",
                                id=",".join(new_broad_ids)
                            ).execute()
                            for item in videos_response.get("items", []):
                                video_data = self._parse_video_data(item)
                                videos.append(video_data)

                except Exception as e:
                    logger.error(f"Fallback search failed: {e}")

            logger.info(f"Found {len(videos)} videos for {skill_name}")
            return videos

        except Exception as e:
            logger.error(f"Error searching videos: {e}")
            return []

    def _parse_video_data(self, video_item: dict) -> dict:
        """Parse YouTube API video data."""
        snippet = video_item["snippet"]
        statistics = video_item.get("statistics", {})
        content_details = video_item["contentDetails"]

        # Parse duration (ISO 8601 format)
        duration_seconds = self._parse_duration(content_details["duration"])

        return {
            "video_id": video_item["id"],
            "title": snippet["title"],
            "channel_name": snippet["channelTitle"],
            "description": snippet.get("description", "")[:500],
            "duration_seconds": duration_seconds,
            "thumbnail_url": snippet["thumbnails"]["high"]["url"],
            "url": f"https://www.youtube.com/watch?v={video_item['id']}",
            "view_count": int(statistics.get("viewCount", 0)),
            "like_count": int(statistics.get("likeCount", 0)),
            "published_at": snippet["publishedAt"],
        }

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

    async def _rank_videos_with_llm(
        self, videos: list[dict], skill_name: str, difficulty_level: str, top_k: int
    ) -> list[dict]:
        """Rank videos by educational value using LLM."""
        try:
            # Prepare video summaries for LLM
            video_summaries = []
            for i, video in enumerate(videos):
                summary = (
                    f"{i+1}. {video['title']} by {video['channel_name']} "
                    f"({video['duration_seconds']//60} min, {video['view_count']:,} views)"  # noqa: E501
                )
                video_summaries.append(summary)

            prompt = f"""You are an expert educator curating a {difficulty_level} learning playlist for "{skill_name}".  # noqa: E501

Rank these {len(videos)} YouTube videos by educational value. Consider:
1. Relevance to {skill_name} at {difficulty_level} level
2. Content quality indicators (title clarity, channel reputation)
3. Progressive learning flow (basics → advanced)
4. Appropriate length (prefer 10-30 min for tutorials)

Videos:
{chr(10).join(video_summaries)}

Return the top {top_k} video numbers in order as a JSON array: {{"rankings": [3, 7, 1, ...]}}"""  # noqa: E501

            response = await llm_service.generate_json(prompt)
            rankings = response.get("rankings", list(range(1, top_k + 1)))

            # Reorder videos based on rankings
            ranked_videos = []
            for rank in rankings[:top_k]:
                if 1 <= rank <= len(videos):
                    video = videos[rank - 1].copy()
                    # Remove fields not needed in response
                    video.pop("description", None)
                    video.pop("like_count", None)
                    ranked_videos.append(video)

            return ranked_videos

        except Exception as e:
            logger.error(f"Error ranking videos with LLM: {e}")
            # Fallback: return videos sorted by views
            return sorted(videos, key=lambda x: x["view_count"], reverse=True)[:top_k]


# Export singleton instance
youtube_curator = YouTubeCuratorService()
