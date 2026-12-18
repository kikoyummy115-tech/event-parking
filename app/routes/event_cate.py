from .main import main
from app.models.event import EventCategory
from flask import redirect, url_for, request, flash
from extension import db
from flask_login import login_required

@main.route("/event-category", methods=["POST"])
@login_required
def create_event_category():
    
    if request.method == "POST":
        name = request.form.get("name")
        
        if not name:
            flash("name is required")
            return redirect(url_for('main.get_events'))
        

        new_cate = EventCategory(name=name)
        db.session.add(new_cate)
        db.session.commit()
    flash("successfully added event category")
    print("Added Event category")
    return redirect(url_for("main.get_events"))


@main.route("/event-category/<event_category_id>/delete", methods=["POST"])
@login_required
def delete_event_category(event_category_id):
    
    event_category = EventCategory.query.get_or_404(event_category_id)
    try:
        db.session.delete(event_category)
        db.session.commit()
        print("Successfully delete category")
    except Exception as e:
        db.session.rollback()
        print("Error could not delete category")
    return redirect(request.referrer)
    