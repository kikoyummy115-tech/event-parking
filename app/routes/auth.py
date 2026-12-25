from flask import Blueprint, request, url_for, redirect, flash, render_template, session
from flask_login import login_user, logout_user, login_required, current_user
from extension import db
from app.models.user import User


from app.utils.email_service import send_otp_email
from app.utils.otp import create_otp, verify_otp


auth = Blueprint("auth", __name__)

# REGISTER NEW ACCOUNT

@auth.route("/sign-up", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username').strip() 
        email = request.form.get('email').strip()
        password = request.form.get('password').strip()

        session["email"] = email
        
        if not username or not email or not password:
            flash('Please fill out all fields', 'danger')
            return render_template('auth/register.html')

        if len(password) < 8:
            flash('Password be at least 8 character', 'warning')
            return redirect(url_for('auth.register'))

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('User already Exist', 'danger')
            return redirect(url_for('auth.register'))
        
        new_user = User(
            username=username,
            email=email,
            role="user",
            email_verified=False,
        )
        new_user.password = password
        
        
        try:
            db.session.add(new_user)
            db.session.commit()
            
            code = create_otp(new_user, "email_verification")
            
            send_otp_email(
                email,
                code,
                "Email Verification"
            )
            
            flash("Check your email for the verification code.", "success")
            return redirect(url_for('auth.verify_email'))
        
        except Exception as e:
            db.session.rollback()
            flash("Could not register. Please try again.", "danger")
            
    return render_template("auth/register.html")

# CHECK EMAIL VERIFY

@auth.route("/verify-email", methods=["GET", "POST"])
def verify_email():
    if request.method == "POST":
        email = session.get("email")
        code = (request.form.get("code") or "").strip()
        user = User.query.filter_by(email=email).first()

        if not user:
            flash("Invalid request", "danger")
            return redirect(url_for("auth.verify_email"))

        if user.email_verified:
            flash("Email already verified", "info")
            return redirect(url_for("auth.login"))

        if verify_otp(user, "email_verification", code):
            user.email_verified = True
            session.clear()
            db.session.commit()
            flash("Email verified successfully!", "success")
            return redirect(url_for("auth.login"))

        flash("Invalid or expired verification code", "danger")
    return render_template("auth/verify_email.html")

# FORGOT PASSWORD

@auth.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        user = User.query.filter_by(email=email).first()

        # Avoid revealing whether an account exists.
        session["email"] = email
        flash(
            "If the account exists, a reset code will be sent.",
            "info"
        )
        if user and user.email_verified:
            code = create_otp(user, "password_reset")
            send_otp_email(
                user.email,
                code,
                "Password Reset"
            )
        return redirect(url_for("auth.reset_password"))
    return render_template("auth/forgot_password.html")


# Reset Password

@auth.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        email = session.get("email")
        code = (request.form.get("code") or "").strip()
        new_password = request.form.get("password") or ""

        user = User.query.filter_by(email=email).first()

        if not user:
            flash("Invalid or expired reset request", "danger")
            return redirect(url_for("auth.reset_password"))

        if len(new_password) < 8:
            flash("Password must be at least 8 characters", "warning")
            return redirect(url_for("auth.reset_password"))

        if verify_otp(user, "password_reset", code):
            user.password = new_password
            session.clear()
            db.session.commit()
            flash("Password changed successfully!", "success")
            return redirect(url_for("auth.login"))
        flash("Invalid or expired code", "danger")
    return render_template("auth/reset_password.html")

# Change Password

@auth.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        current_password = request.form.get("current_password") or ""
        new_password = request.form.get("new_password") or ""
        confirm_password = request.form.get("confirm_password") or ""

        if not current_user.verify_password(current_password):
            flash("Current password is incorrect", "danger")
            return redirect(url_for("auth.change_password"))

        if len(new_password) < 8:
            flash("Password must be at least 8 characters", "warning")
            return redirect(url_for("auth.change_password"))

        if new_password != confirm_password:
            flash("Passwords do not match", "danger")
            return redirect(url_for("auth.change_password"))

        current_user.password = new_password
        db.session.commit()
        flash("Password updated successfully", "success")
        return redirect(url_for("main.get_events"))
    return render_template("auth/change_password.html")


@auth.route("/login", methods=['GET', "POST"])
def login():
    "Login in user required username and password"

    if request.method == 'POST':
        email = request.form.get('email').strip()
        password = request.form.get('password').strip()
        user = User.query.filter_by(email=email).first()
        
        if user and user.verify_password(password):
            if not user.email_verified:
                flash("Please verify your email first.", "warning")
                return redirect(url_for("auth.verify_email"))

            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('main.get_events'))
        flash("Invalid email or password", "danger")
    return render_template('auth/login.html')


@auth.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():    
    logout_user()
    flash("Successfully logout account", 'success')
    return redirect(url_for('auth.login'))
