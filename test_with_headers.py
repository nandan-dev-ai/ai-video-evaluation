from youtube_transcript_api import YouTubeTranscriptApi

# Try with custom headers
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

video_id = 'dQw4w9WgXcQ'
lang = 'en'

try:
    api = YouTubeTranscriptApi()
    
    print("Step 1: Listing transcripts...")
    transcripts = api.list(video_id)
    print(f"✓ Transcripts available")
    
    print("\nStep 2: Finding manually created English transcript...")
    manual_tx = transcripts.find_manually_created_transcript([lang])
    print(f"✓ Found: {manual_tx.language_code}")
    
    print("\nStep 3: Fetching with headers...")
    # Try with headers
    fetched = manual_tx.fetch(headers=headers)
    text = " ".join([item["text"] for item in fetched])
    print(f"✓ Success! Text length: {len(text)}")
    print(f"✓ First 300 chars: {text[:300]}")
    
except Exception as e:
    print(f"✗ Error: {type(e).__name__}")
    print(f"   {str(e)[:200]}")
