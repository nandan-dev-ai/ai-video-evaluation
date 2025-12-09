from flask import Blueprint, request, jsonify
from src.services.youtube_service import YouTubeService
import logging

youtube_bp = Blueprint('youtube', __name__)
service = YouTubeService()
logger = logging.getLogger(__name__)

@youtube_bp.route("/transcription", methods=["POST"])
def get_transcription():
    """
    Get just the transcription/subtitles for a YouTube video
    
    Request body:
    {
        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "lang": "en"  (optional, defaults to "en")
    }
    
    Response:
    {
        "success": true,
        "video_id": "dQw4w9WgXcQ",
        "transcription": {
            "available": true,
            "text": "Full subtitle text...",
            "length": 5000,
            "language": "en",
            "source": "manual"  (or "generated", "direct", "openai")
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data or "url" not in data:
            return jsonify({
                "error": "Missing 'url' parameter",
                "success": False
            }), 400
        
        url = data.get("url", "").strip()
        lang = data.get("lang", "en").strip()
        
        if not url:
            return jsonify({
                "error": "URL cannot be empty",
                "success": False
            }), 400
        
        # Validate and extract video ID
        if not service.is_valid_youtube_url(url):
            return jsonify({
                "error": "Invalid YouTube URL",
                "success": False
            }), 400
        
        video_id = service.extract_video_id(url)
        if not video_id:
            return jsonify({
                "error": "Could not extract video ID from URL",
                "success": False
            }), 400
        
        # Get transcription
        logger.info(f"Getting transcription for {video_id} in {lang}")
        transcription = service.get_transcription(video_id, lang=lang)
        
        if transcription:
            return jsonify({
                "success": True,
                "video_id": video_id,
                "transcription": {
                    "available": True,
                    "text": transcription.get("text"),
                    "length": len(transcription.get("text", "")),
                    "language": transcription.get("language"),
                    "source": transcription.get("source")
                }
            }), 200
        else:
            return jsonify({
                "success": False,
                "video_id": video_id,
                "transcription": {
                    "available": False,
                    "text": None,
                    "length": 0,
                    "error": "Could not retrieve transcription. Your IP may be blocked by YouTube. Try again in 2-4 hours."
                }
            }), 200
        
    except Exception as e:
        logger.error(f"Error getting transcription: {e}")
        return jsonify({
            "error": str(e),
            "success": False
        }), 500

@youtube_bp.route("/demo", methods=["GET"])
def demo_transcription():
    """
    Demo endpoint showing sample transcription structure
    """
    return jsonify({
        "success": True,
        "video_id": "dQw4w9WgXcQ",
        "message": "This is a demo of the transcription endpoint",
        "transcription": {
            "available": True,
            "text": "Never gonna give you up, never gonna let you down, never gonna run around and desert you...",
            "length": 8923,
            "language": "en",
            "source": "manual"
        },
        "note": "Real endpoint requires YouTube API access. Your IP may be blocked - try again in 2-4 hours."
    }), 200

@youtube_bp.route("/evaluate", methods=["POST"])
def evaluate_youtube_video():
    """
    Comprehensive YouTube video evaluation endpoint
    Returns all information in a single response:
    - Video metadata & validation
    - Transcription
    - AI analysis (summary, problem statement, solution)
    - Screenshots
    
    Request body:
    {
        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    }
    
    Response:
    {
        "success": true,
        "video_id": "dQw4w9WgXcQ",
        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "video_info": {
            "video_id": "dQw4w9WgXcQ",
            "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        },
        "transcription": {
            "available": true,
            "text": "Full transcription text...",
            "length": 5000
        },
        "ai_analysis": {
            "summary": "...",
            "problem_statement": "...",
            "solution": "..."
        },
        "screenshots": {
            "available": true,
            "urls": ["https://img.youtube.com/vi/..."],
            "count": 3
        },
        "evaluation": {
            "url_valid": true,
            "video_id_extracted": true,
            "transcription_available": true,
            "ai_analysis_complete": true,
            "screenshots_available": true,
            "message": "Complete evaluation successful"
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data or "url" not in data:
            return jsonify({
                "error": "Missing 'url' parameter",
                "success": False
            }), 400
        
        url = data.get("url", "").strip()
        if not url:
            return jsonify({
                "error": "URL cannot be empty",
                "success": False
            }), 400
        
        # Perform comprehensive evaluation
        result = service.evaluate_video_comprehensive(url)
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({
            "error": str(e),
            "success": False
        }), 400
    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "success": False,
            "details": str(e)
        }), 500
