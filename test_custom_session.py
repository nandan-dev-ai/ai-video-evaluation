from youtube_transcript_api import YouTubeTranscriptApi
from requests import Session
import traceback

video_id = 'dQw4w9WgXcQ'
lang = 'en'

http_client = Session()
http_client.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})

try:
    api = YouTubeTranscriptApi(http_client=http_client)
    
    print("Step 1: Listing transcripts...")
    transcripts = api.list(video_id)
    print(f"✓ Transcripts available")
    
    print("\nStep 2: Finding manually created English transcript...")
    manual_tx = transcripts.find_manually_created_transcript([lang])
    print(f"✓ Found: {manual_tx.language_code}")
    
    print("\nStep 3: Fetching transcript...")
    fetched = manual_tx.fetch()
    text = " ".join([item["text"] for item in fetched])
    print(f"✓ Success! Text length: {len(text)}")
    print(f"✓ First 300 chars: {text[:300]}")
    
except Exception as e:
    print(f"✗ Error: {type(e).__name__}")
    traceback.print_exc()
