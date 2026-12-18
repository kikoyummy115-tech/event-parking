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

# CREATE KNOWLEDGE
# @main.route("/api/knowledge", methods=["POST"])
# def create_knowledge():

#     data = request.get_json(silent=True) or {}

#     title = data.get("title", "").strip()
#     content = data.get("content", "").strip()
#     keywords = data.get("keywords", "")
#     category_id = data.get("category_id")

#     if not title or not content or not category_id:
#         return jsonify({
#             "error": "Title, content and category_id are required"
#         }), 400

#     category = db.session.get(Category, category_id)

#     if category is None:
#         return jsonify({"error": "Category not found"}), 404

#     knowledge = Knowledge(
#         title=title,
#         content=content,
#         keywords=keywords,
#         category_id=category.id
#     )

#     db.session.add(knowledge)
#     db.session.commit()

#     return jsonify({
#         "message": "Knowledge created",
#         "id": knowledge.id,
#         "title": knowledge.title
#     }), 201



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


