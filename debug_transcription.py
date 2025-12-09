from src.services.youtube_service import YouTubeService
import traceback

s = YouTubeService()
try:
    result = s.get_transcription('dQw4w9WgXcQ', 'en')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()
