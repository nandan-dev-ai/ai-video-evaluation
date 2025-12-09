import re
from typing import Dict, List, Optional
import requests
import tempfile
from pytube import YouTube
from urllib.parse import urlparse, parse_qs
import os
from dotenv import load_dotenv
import logging

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class YouTubeService:
    """Service for extracting and evaluating YouTube video information"""
    
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.youtube_api_key = os.getenv("YOUTUBE_API_KEY")
    
    @staticmethod
    def extract_video_id(url: str) -> Optional[str]:
        """Extract video ID from YouTube URL"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    @staticmethod
    def is_valid_youtube_url(url: str) -> bool:
        """Validate if URL is a valid YouTube URL"""
        youtube_regex = r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/'
        return re.match(youtube_regex, url) is not None
    
    def get_video_info(self, video_id: str) -> Dict:
        """
        Get basic video metadata (without API key - using public data)
        Note: Full video details require YouTube Data API key
        """
        return {
            "video_id": video_id,
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "status": "extracted"
        }
    
    def get_transcription(self, video_id: str, lang: str = "en") -> Optional[Dict]:
        """
        Get video transcription (closed captions) using several strategies.
        Returns a dict with keys: text, language, source (one of 'manual','generated','direct','openai')
        or None if not available.
        """
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
            from requests import Session
            
            # Create a session with custom headers to avoid IP blocking
            http_client = Session()
            http_client.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            })
            
            api = YouTubeTranscriptApi(http_client=http_client)
            
            # Try to fetch transcript in requested language
            try:
                logger.info(f"Fetching transcript for {video_id} in {lang}")
                transcript = api.fetch(video_id, languages=[lang])
                transcription = " ".join([item["text"] for item in transcript])
                logger.info(f"✓ Got direct transcript: {len(transcription)} chars")
                return {"text": transcription, "language": lang, "source": "direct"}
            except Exception as e:
                logger.warning(f"Direct fetch failed: {type(e).__name__}")
                # Transcript not available via direct fetch; try to list and pick manually created or generated
                try:
                    transcripts = api.list(video_id)
                    
                    # Try to find manually created transcript in requested language
                    try:
                        manual_tx = transcripts.find_manually_created_transcript([lang])
                        fetched = manual_tx.fetch()
                        transcription = " ".join([item["text"] for item in fetched])
                        return {"text": transcription, "language": manual_tx.language_code, "source": "manual"}
                    except Exception:
                        pass
                    
                    # Try to find generated (auto) transcript in requested language
                    try:
                        gen_tx = transcripts.find_generated_transcript([lang])
                        fetched = gen_tx.fetch()
                        transcription = " ".join([item["text"] for item in fetched])
                        return {"text": transcription, "language": gen_tx.language_code, "source": "generated"}
                    except Exception:
                        pass
                    
                    # If no exact language match, find any transcript (will use first available)
                    try:
                        any_tx = transcripts.find_transcript([lang])
                        fetched = any_tx.fetch()
                        transcription = " ".join([item["text"] for item in fetched])
                        return {"text": transcription, "language": any_tx.language_code, "source": "any"}
                    except Exception:
                        pass
                        
                except Exception:
                    pass

        except Exception:
            # youtube_transcript_api not available or unexpected error; proceed to fallback
            pass

        # If transcript not available via API, attempt to download audio and use OpenAI speech-to-text
        try:
            if not self.openai_api_key:
                return None

            # Download highest bitrate audio stream to temporary file
            yt_url = f"https://www.youtube.com/watch?v={video_id}"
            yt = YouTube(yt_url)
            stream = yt.streams.filter(only_audio=True).order_by("abr").desc().first()
            if not stream:
                return None

            tmp_dir = tempfile.gettempdir()
            tmp_file = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False, dir=tmp_dir)
            tmp_file.close()
            out_path = tmp_file.name
            try:
                stream.download(output_path=tmp_dir, filename=os.path.basename(out_path))
            except Exception:
                # Some pytube versions expect filename without path
                stream.download(output_path=tmp_dir)

            # Transcribe audio using OpenAI (Whisper) if available
            try:
                from openai import OpenAI
                client = OpenAI(api_key=self.openai_api_key)
                with open(out_path, "rb") as audio_file:
                    # use the audio transcription endpoint
                    resp = client.audio.transcriptions.create(model="whisper-1", file=audio_file)
                    # response handling: prefer 'text' or 'transcript'
                    transcript_text = None
                    if hasattr(resp, "text"):
                        transcript_text = resp.text
                    elif isinstance(resp, dict) and "text" in resp:
                        transcript_text = resp.get("text")
                    elif isinstance(resp, dict) and "transcript" in resp:
                        transcript_text = resp.get("transcript")
                    else:
                        # try str
                        transcript_text = str(resp)

                return {"text": transcript_text, "language": lang, "source": "openai"}
            except Exception:
                return None
            finally:
                try:
                    os.remove(out_path)
                except Exception:
                    pass
        except Exception:
            return None
    
    def analyze_with_gpt(self, transcription: str) -> Dict:
        """
        Analyze transcription using OpenAI GPT-4.1 API
        Extracts: summary, problem statement, solution
        """
        if not self.openai_api_key:
            return {
                "error": "OPENAI_API_KEY not configured",
                "summary": None,
                "problem_statement": None,
                "solution": None
            }
        
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.openai_api_key)
            
            prompt = f"""Analyze the following YouTube video transcription and extract:
1. A concise summary (2-3 sentences)
2. The main problem statement (if any)
3. The proposed solution (if any)

Transcription:
{transcription[:2000]}  # Limit to first 2000 chars for cost

Provide the response in JSON format:
{{
    "summary": "...",
    "problem_statement": "...",
    "solution": "..."
}}"""
            
            response = client.chat.completions.create(
                model="gpt-4-turbo",
                messages=[
                    {"role": "system", "content": "You are an AI assistant that analyzes video content."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            import json
            result_text = response.choices[0].message.content
            
            # Parse JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            else:
                return {
                    "summary": result_text,
                    "problem_statement": None,
                    "solution": None
                }
                
        except Exception as e:
            return {
                "error": str(e),
                "summary": None,
                "problem_statement": None,
                "solution": None
            }
    
    def extract_video_screenshots(self, video_id: str, num_frames: int = 3) -> List[str]:
        """
        Extract key screenshots from video
        Returns list of image URLs or base64 encoded images
        """
        try:
            # Generate thumbnail URLs from YouTube
            thumbnail_urls = [
                f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",
                f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
                f"https://img.youtube.com/vi/{video_id}/mqdefault.jpg",
            ]
            
            # Verify which thumbnails are available
            available_thumbnails = []
            for url in thumbnail_urls:
                try:
                    response = requests.head(url, timeout=5)
                    if response.status_code == 200:
                        available_thumbnails.append(url)
                except:
                    pass
            
            return available_thumbnails[:num_frames] if available_thumbnails else []
            
        except Exception as e:
            return []
    
    def evaluate_video_comprehensive(self, url: str) -> Dict:
        """
        Comprehensive evaluation of YouTube video
        Extracts all data in a single call:
        - Video metadata & validation
        - Transcription
        - AI analysis (summary, problem statement, solution)
        - Screenshots
        """
        # Validate URL
        if not self.is_valid_youtube_url(url):
            raise ValueError("Invalid YouTube URL format")
        
        # Extract video ID
        video_id = self.extract_video_id(url)
        if not video_id:
            raise ValueError("Could not extract video ID from URL")
        
        # Get video info
        video_info = self.get_video_info(video_id)
        
        # Initialize tracking flags
        transcription_available = False
        ai_analysis_complete = False
        screenshots_available = False
        
        # Extract transcription
        transcription_text = None
        transcription_meta = None
        transcription = self.get_transcription(video_id)
        if transcription and isinstance(transcription, dict):
            transcription_available = True
            transcription_text = transcription.get("text")
            transcription_meta = transcription

        # AI Analysis
        ai_analysis = None
        if transcription_text:
            ai_analysis = self.analyze_with_gpt(transcription_text)
            ai_analysis_complete = True

        # Extract screenshots
        screenshots = self.extract_video_screenshots(video_id)
        if screenshots:
            screenshots_available = True

        result = {
            "success": True,
            "video_id": video_id,
            "url": url,
            "video_info": video_info,
            "transcription": {
                "available": transcription_available,
                "text": transcription_text[:500] + "..." if transcription_text and len(transcription_text) > 500 else transcription_text,
                "length": len(transcription_text) if transcription_text else 0,
                "language": transcription_meta.get("language") if transcription_meta else None,
                "source": transcription_meta.get("source") if transcription_meta else None
            },
            "ai_analysis": ai_analysis or {},
            "screenshots": {
                "available": screenshots_available,
                "urls": screenshots,
                "count": len(screenshots)
            },
            "evaluation": {
                "url_valid": True,
                "video_id_extracted": True,
                "transcription_available": transcription_available,
                "ai_analysis_complete": ai_analysis_complete,
                "screenshots_available": screenshots_available,
                "message": "Complete evaluation successful"
            }
        }
        
        return result