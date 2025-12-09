#!/usr/bin/env python3
"""
Mock test to demonstrate the subtitles endpoint structure.
In production, YouTube captions will be fetched via youtube-transcript-api.
"""
from src.services.youtube_service import YouTubeService

# Mock result that would be returned if captions were available
mock_result = {
    "success": True,
    "video_id": "dQw4w9WgXcQ",
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "video_info": {
        "video_id": "dQw4w9WgXcQ",
        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "status": "extracted"
    },
    "transcription": {
        "available": True,
        "text": "Never gonna give you up, never gonna let you down...",
        "length": 1234,
        "language": "en",
        "source": "manual"  # or "generated", "direct", "openai"
    },
    "ai_analysis": {
        "summary": "A music video",
        "problem_statement": None,
        "solution": None
    },
    "screenshots": {
        "available": True,
        "urls": ["https://img.youtube.com/vi/dQw4w9WgXcQ/maxresdefault.jpg"],
        "count": 1
    },
    "evaluation": {
        "url_valid": True,
        "video_id_extracted": True,
        "transcription_available": True,
        "ai_analysis_complete": True,
        "screenshots_available": True,
        "message": "Complete evaluation successful"
    }
}

print("Mock YouTube Evaluation API Response Structure:")
print("=" * 60)
import json
print(json.dumps(mock_result, indent=2))

print("\n\nNOTE: Your IP is currently blocked by YouTube.")
print("This is blocking the retrieval of actual captions.")
print("\nTo use the real endpoint:")
print("1. Wait a few hours for the IP block to clear, OR")
print("2. Use a proxy (see youtube-transcript-api documentation), OR")
print("3. Try with a different YouTube video ID")
print("\nThe API structure is ready - just need to wait for IP unblock!")
