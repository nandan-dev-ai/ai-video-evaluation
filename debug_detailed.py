from youtube_transcript_api import YouTubeTranscriptApi
import traceback

video_id = 'dQw4w9WgXcQ'
lang = 'en'

try:
    api = YouTubeTranscriptApi()
    
    print("Step 1: Trying to fetch transcript...")
    try:
        transcript = api.fetch(video_id, languages=[lang])
        print(f"✓ Got direct transcript: {len(transcript)} items")
        text = " ".join([item["text"] for item in transcript])
        print(f"✓ Text preview: {text[:200]}")
    except Exception as e:
        print(f"✗ Fetch failed: {str(e)[:100]}")
        
        print("\nStep 2: Trying to list transcripts...")
        try:
            transcripts = api.list(video_id)
            print(f"✓ Transcripts object available")
            
            print(f"\nStep 3: Finding manually created transcript...")
            try:
                manual_tx = transcripts.find_manually_created_transcript([lang])
                print(f"✓ Found manually created: {manual_tx.language_code}")
                fetched = manual_tx.fetch()
                text = " ".join([item["text"] for item in fetched])
                print(f"✓ Got text: {text[:200]}")
            except Exception as e3:
                print(f"✗ Manually created not found: {e3}")
                
                print(f"\nStep 4: Finding generated transcript...")
                try:
                    gen_tx = transcripts.find_generated_transcript([lang])
                    print(f"✓ Found generated: {gen_tx.language_code}")
                    fetched = gen_tx.fetch()
                    text = " ".join([item["text"] for item in fetched])
                    print(f"✓ Got text: {text[:200]}")
                except Exception as e4:
                    print(f"✗ Generated not found: {e4}")
                
        except Exception as e2:
            print(f"✗ Listing failed: {e2}")
            traceback.print_exc()
            
except Exception as outer:
    print(f"✗ Outer exception: {outer}")
    traceback.print_exc()
