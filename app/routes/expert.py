from .main import main
from app.models.expert_model import Category, Knowledge, Question
from flask import redirect, url_for, request, flash, render_template
from extension import db
from flask_login import login_required

@main.route("/knowledge", methods=["GET"])
@login_required
def knowledge():
    
    query = Knowledge.query.all()
    categories = Category.query.all()
    return render_template("page/expert_train.html", knowledges=query, categories=categories)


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


# @main.route("/knowledge/update", methods=["PUT"])
# def update_knowledge():
#     return "Update"


# @main.route("/knowledge/delete", methods=["DELETE"])
# def delete_knowledge():
#     return "delete"