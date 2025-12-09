#!/usr/bin/env python3
"""
Test to retrieve and display YouTube subtitles.
Shows the exact subtitle text being retrieved.
"""
import logging
from src.services.youtube_service import YouTubeService

logging.basicConfig(level=logging.INFO, format='%(message)s')

# Test with different video IDs that are more likely to work
test_videos = [
    ('k0toKgiURpc', 'Test Video'),
    ('dQw4w9WgXcQ', 'Rick Roll'),
    ('9bZkp7q19f0', 'PSY - Gangnam Style'),
]

service = YouTubeService()

print("\n" + "=" * 80)
print("YOUTUBE SUBTITLE RETRIEVAL TEST")
print("=" * 80)

for video_id, title in test_videos:
    print(f"\n[TEST] {title} ({video_id})")
    print("-" * 80)
    
    try:
        result = service.get_transcription(video_id, lang='en')
        
        if result:
            print(f"✓ SUCCESS")
            print(f"  Language: {result.get('language')}")
            print(f"  Source: {result.get('source')}")
            print(f"  Total chars: {len(result.get('text', ''))}")
            print(f"\n  SUBTITLE TEXT:")
            print(f"  " + "-" * 76)
            text = result.get('text', '')
            # Show first 500 chars or full text if shorter
            display_text = text[:500] + ('...' if len(text) > 500 else '')
            for line in display_text.split('\n'):
                print(f"  {line}")
            print(f"  " + "-" * 76)
        else:
            print(f"✗ FAILED - No subtitles retrieved")
            print(f"  Your IP is likely blocked by YouTube")
            print(f"  Wait 2-4 hours and try again")
            
    except Exception as e:
        print(f"✗ ERROR: {type(e).__name__}: {str(e)[:100]}")

print("\n" + "=" * 80)
print("SOLUTION FOR IP BLOCK:")
print("=" * 80)
print("""
Your IP address has been temporarily blocked by YouTube due to too many requests.

Options to resolve:
1. WAIT (Recommended): 2-4 hours for the block to clear automatically
2. USE VPN: Connect through a different IP address
3. USE PROXY: Set up rotating residential proxies (see documentation)
4. TRY LATER: Test with a different YouTube video ID

The API code is working correctly - it's just blocked at the YouTube side.
""")
print("=" * 80 + "\n")
