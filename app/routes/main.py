from flask import Blueprint, render_template, redirect, url_for, request, session, current_app, flash, abort
from datetime import datetime
from extension import db
from app.models.event import Event, Schedule, Book, EventCategory
from app.models.user import User
from sqlalchemy import or_
from flask_login import login_required, current_user

import cloudinary
import cloudinary.uploader


main = Blueprint("main", __name__)

@main.route('/', methods=['GET'])
def explore_events():
    latest_events = Event.query.order_by(Event.created_at.desc()).limit(3).all()
    count_events = Event.query.count()
    count_users = User.query.count()
    
    return render_template("page/explore.html", events=latest_events, count_events=count_events, count_users=count_users)


@main.route("/events", methods=["GET"])
@login_required
def get_events():
    selected_categories = request.args.getlist("event_category")
    search_query = request.args.get("q", "").strip()
  
    page = request.args.get("page", 1, type=int)
    per_page = 18
    
    query = Event.query.order_by(Event.created_at.desc())
    
    if selected_categories:
        for cat_id in selected_categories:
            query = query.filter(Event.event_categories.any(EventCategory.id == cat_id))

    if search_query:
        query = query.filter(
            or_(
                Event.title.ilike(f"%{search_query}%"),
                Event.description.ilike(f"%{search_query}%")
            )
        )

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    event_categories = EventCategory.query.all()
    return render_template( 
        "./page/events.html",
        events=pagination.items,
        pagination=pagination,
        search_query=search_query,
        selected_categories=selected_categories,        
        event_categories=event_categories
    )


@main.route("/profile", methods=['GET'])
@login_required
def profile():
    return render_template("page/profile.html")


@main.route("/event/create", methods=["POST"])
@login_required
def create_event():
    
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
            
            
        event_category_ids = request.form.getlist("categories")
        selected_categories = EventCategory.query.filter(EventCategory.id.in_(event_category_ids)).all()
        

        
        image = request.files.get("image")

        upload_result = None
        
        try:
            upload_result = cloudinary.uploader.upload(
                image,
                resource_type="auto"
            )
            
            image_url = upload_result["secure_url"]
            public_url = upload_result["public_id"]
            
            # Create Event
            event = Event(
                title=title,
                image_url=image_url,
                public_id=public_url,
                description=description,
                event_categories=selected_categories,
                user_id=current_user.id
            )
            db.session.add(event)
            db.session.commit()
            flash("Successfully Added New Event", 'success')
        except Exception as e:
            db.session.rollback()
            print("Error Uploading", e)

    return redirect(url_for('main.get_events'))


@main.route("/event/<event_id>/update", methods=["POST"])
@login_required
def update_event(event_id):

    # 1. Find the event and verify ownership
    event = Event.query.filter_by(
        id=event_id,
        user_id=current_user.id
    ).first_or_404()

    if current_user.role != "host":
        abort(403)

    try:
        # 2. Get updated form data
        event.title = request.form.get("title", "").strip()
        event.description = request.form.get("description", "").strip()

        if not event.title or not event.description:
            flash("Title and description are required.", "error")
            return redirect(url_for("main.get_events"))

        # 3. Update categories
        category_ids = request.form.getlist("categories")

        selected_categories = EventCategory.query.filter(
            EventCategory.id.in_(category_ids)
        ).all()

        event.event_categories = selected_categories

        # 4. Update image only if a new image was uploaded
        image = request.files.get("image")

        if image and image.filename:
            old_public_id = event.public_id

            upload_result = cloudinary.uploader.upload(
                image,
                resource_type="auto"
            )

            event.image_url = upload_result["secure_url"]
            event.public_id = upload_result["public_id"]

        # 5. Save changes
        db.session.commit()

        # 6. Delete old Cloudinary image after successful database commit
        if image and image.filename and old_public_id:
            try:
                cloudinary.uploader.destroy(old_public_id)
            except Exception as image_error:
                print("Old image deletion failed:", image_error)

        flash("Event successfully updated!", "success")

    except Exception as e:
        db.session.rollback()
        print("Error updating event:", e)
        flash("Failed to update event.", "error")
    return redirect(url_for("main.get_events"))




# update , delete
@main.route("/event/<event_id>/delete", methods=["POST"])
@login_required
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    
    if not event:
        print("Event does not exist")
        return redirect(url_for('main.get_events'))
        
        
    try:
        cloudinary.uploader.destroy(
            event.public_id
        )
        
        db.session.delete(event)
        db.session.commit()
        print("successfull deleted event")
            
    except:
        print("Error deleting event")
    return redirect(url_for('main.get_events'))


# View detail event

@main.route("/event/<event_id>", methods=['GET'])
@login_required
def event(event_id):
    event = Event.query.get_or_404(event_id)
    
    schedules = event.schedules
    print(event_id)
    return render_template('page/event_detail.html', event=event, schedules=schedules)


#create schedule for event

@main.route("/schedule/<event_id>", methods=['POST'])
@login_required
def create_schedule(event_id):
    
    if request.method == "POST":
        location = request.form.get("location")
        location_link = request.form.get("location_link")
        
        start_date_str = request.form.get("start_date") # Expected: YYYY-MM-DD
        end_date_str = request.form.get("end_date")     # Expected: YYYY-MM-DD
        time_str = request.form.get("time")             # Expected: HH:MM
        end_time_str = request.form.get("end_time")
        
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        event_time = datetime.strptime(time_str, "%H:%M").time()
        end_time = datetime.strptime(end_time_str, "%H:%M").time()
        
        
        
        try:
            schedule = Schedule(
                location=location,
                location_link=location_link,
                start_date=start_date,
                end_date=end_date,
                time=event_time,
                end_time=end_time,
                event_id=event_id
            )
            
            db.session.add(schedule)
            db.session.commit()
            print("Successfull Added")
        except Exception as e:
            db.session.rollback()
            print("Errorr creating schedule", e)
    return redirect(url_for("main.event", event_id=event_id))




@main.route("/schedule/<schedule_id>/delete", methods=["POST"])
@login_required
def delete_schedule(schedule_id):
    
    schedule = Schedule.query.get_or_404(schedule_id)
    try:
        db.session.delete(schedule)
        db.session.commit()
        
        flash("Successfully delete schedule")
    except Exception as e:
        db.session.rollback()
        print("Error could not delete schedule")
    return redirect(request.referrer)



@main.route("/click-caputure", methods=["GET"])
@login_required
def click_capture():
    book = Book.query.get_or_404("5cff327a-7736-4871-adc1-05c53e692ec9")
    book.number_of_clicked += 1
    db.session.commit()
    return redirect(request.referrer or "/")



@main.route("/ai-chat", methods=["GET"])
@login_required
def ai_chat():
    return render_template("tools/ai_chat.html")



@main.route('/set-language/<lang>')
def set_language(lang):
    if lang in current_app.config['LANGUAGES']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('main.index'))