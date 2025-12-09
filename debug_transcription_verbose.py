#!/usr/bin/env python3
import logging
from src.services.youtube_service import YouTubeService

# Enable detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

print("=" * 70)
print("Testing YouTube Subtitle Retrieval")
print("=" * 70)

service = YouTubeService()
video_id = 'dQw4w9WgXcQ'

print(f"\nAttempting to get subtitles for: {video_id}")
print("-" * 70)

result = service.get_transcription(video_id, lang='en')

print("-" * 70)
if result:
    print(f"\n[SUCCESS] Subtitles retrieved:")
    print(f"  Language: {result['language']}")
    print(f"  Source: {result['source']}")
    print(f"  Length: {len(result['text'])} characters")
    print(f"  Preview: {result['text'][:200]}...")
else:
    print(f"\n[FAILED] No subtitles available")
    print(f"\nThis is likely due to:")
    print(f"1. Your IP being blocked by YouTube (MOST LIKELY)")
    print(f"2. Video not having captions available")
    print(f"3. API connectivity issues")
    print(f"\nSOLUTION: Wait 2-4 hours for IP block to clear, then try again.")

print("=" * 70)
