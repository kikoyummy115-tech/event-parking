from .main import main
from app.models.expert_model import Category, Knowledge, Question
from flask import redirect, url_for, request, flash, render_template
from extension import db
from flask_login import login_required, current_user
from flask import request, render_template, abort
from sqlalchemy import or_


@main.route("/knowledge", methods=["GET"])
@login_required
def knowledge():
    page = request.args.get("page", 1, type=int)
    search_query = request.args.get("q", "").strip()
    selected_categories = request.args.getlist("event_category")

    query = Knowledge.query

    # 1. Apply search filter (title, content, or keywords)
    if search_query:
        query = query.filter(
            or_(
                Knowledge.title.ilike(f"%{search_query}%"),
                Knowledge.content.ilike(f"%{search_query}%"),
                Knowledge.keywords.ilike(f"%{search_query}%"),
            )
        )

    # 2. Apply category filter
    if selected_categories:
        query = query.filter(Knowledge.category_id.in_(selected_categories))

    # 3. Paginate results (e.g., 9 items per page to fit your 3-column grid)
    pagination = query.order_by(Knowledge.id.desc()).paginate(
        page=page, per_page=9, error_out=False
    )

    categories = Category.query.all()

    return render_template(
        "page/expert_train.html",
        knowledges=pagination.items,
        pagination=pagination,
        categories=categories,
        search_query=search_query,
        selected_categories=selected_categories,
    )


@main.route("/knowledge/create", methods=["POST"])
@login_required
def create_knowledge():
    
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        keywords = request.form.get("keywords", "")
        category_id = request.form.get("category_id")
        
        try:
            new_knowledge = Knowledge(
                title=title,
                content=content,
                keywords=keywords,
                category_id=category_id
            )
            db.session.add(new_knowledge)
            db.session.commit()
        except:
            print("Error Event")
            return redirect(url_for("main.knowledge"))
        
    return redirect(url_for("main.knowledge"))


@main.route("/knowledge/<knowledge_id>/update", methods=["POST"])
@login_required
def update_knowledge(knowledge_id):
    knowledge = Knowledge.query.get_or_404(knowledge_id)

    if current_user.role != "host":
        abort(403)

    knowledge.title = request.form.get("title")
    knowledge.content = request.form.get("content")
    knowledge.keywords = request.form.get("keywords")
    category_id = request.form.get("category_id")
    category = Category.query.get_or_404(category_id)
    knowledge.category_id = category.id

    db.session.commit()
    flash("Knowledge updated successfully!", "success")

    return redirect(url_for("main.knowledge"))



@main.route("/knowledge/<knowledge_id>/delete", methods=["POST"])
@login_required
def delete_knowledge(knowledge_id):

    if current_user.role != "host":
        abort(403)

    knowledge = Knowledge.query.get_or_404(knowledge_id)

    db.session.delete(knowledge)
    db.session.commit()

    flash("Knowledge deleted successfully!", "success")

    return redirect(url_for("main.knowledge"))