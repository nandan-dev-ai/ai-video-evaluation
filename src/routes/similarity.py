from flask import Blueprint, request, jsonify
from src.services.similarity_service import SimilarityService

similarity_bp = Blueprint('similarity', __name__)
service = SimilarityService()

@similarity_bp.route("/check", methods=["POST"])
def check_similarity():
    """Endpoint to check idea similarity"""
    try:
        data = request.get_json()
        
        new_idea = {
            "title": data.get("newIdea", {}).get("title"),
            "problem_statement": data.get("newIdea", {}).get("problem_statement"),
            "solution": data.get("newIdea", {}).get("solution"),
            "keywords": data.get("newIdea", {}).get("keywords")
        }
        
        existing_ideas = data.get("existingIdeas", [])
        
        result = service.check_similarity(new_idea, existing_ideas)
        return jsonify(result), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500