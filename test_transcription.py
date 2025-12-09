import requests
from youtube_transcript_api import YouTubeTranscriptApi

video_id = 'dQw4w9WgXcQ'

print("=== Testing YouTube Transcript API ===")
try:
    api = YouTubeTranscriptApi()
    transcript = api.fetch(video_id, languages=['en'])
    print(f"Got transcript: {len(transcript)} items")
    print(f"First item: {transcript[0] if transcript else 'empty'}")
except Exception as e:
    print(f"Error getting transcript: {e}")

print("\n=== Testing Transcript Listing ===")
try:
    api = YouTubeTranscriptApi()
    transcript_list = api.list(video_id)
    print(f"Available transcripts: {transcript_list}")
except Exception as e:
    print(f"Error listing transcripts: {e}")

print("\n=== Testing timedtext endpoint ===")
url = f'https://www.youtube.com/api/timedtext?lang=en&v={video_id}&fmt=json3'
r = requests.get(url, timeout=6)
print(f'Status: {r.status_code}')
print(f'Response length: {len(r.text)}')
print(f'First 300 chars: {r.text[:300]}')
