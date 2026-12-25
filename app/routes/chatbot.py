from extension import db
from flask import request, jsonify
from .main import main

from app.models.expert_model import Category, Knowledge, Question
from app.services.expert_engine import recommend_solution

# Expert System

# CREATE CATEGORY
@main.route("/api/categories", methods=["POST"])
def create_category():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()

    if not name:
        return jsonify({"error": "Category name is required"}), 400

    category = Category(name=name)

    db.session.add(category)
    db.session.commit()

    return jsonify({
        "message": "Category created",
        "id": category.id,
        "name": category.name
    }), 201


# READ ALL KNOWLEDGE
@main.route("/api/knowledge", methods=["GET"])
def get_knowledge():

    items = Knowledge.query.order_by(
        Knowledge.id.desc()
    ).all()

    return jsonify([
        {
            "id": item.id,
            "title": item.title,
            "content": item.content,
            "keywords": item.keywords,
            "category": item.category.name
        }
        for item in items
    ])

# ASK THE EXPERT SYSTEM
@main.route("/api/ask", methods=["POST"])
def ask_expert():

    data = request.get_json(silent=True) or {}

    question_text = data.get("question", "").strip()

    if not question_text:
        return jsonify({
            "error": "Question is required"
        }), 400

    # Save the user's question
    question = Question(
        question_text=question_text
    )

    db.session.add(question)

    # Find matching knowledge
    results = recommend_solution(question_text)

    db.session.commit()

    return jsonify({
        "question": question_text,
        "recommendations": results,
        "message": (
            "Solutions found"
            if results
            else "No matching knowledge found"
        )
    })


