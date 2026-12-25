import secrets
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from extension import db
from app.models.auth_token import AuthToken


def generate_otp():
    return f"{secrets.randbelow(1_000_000):06d}"


def create_otp(user, purpose):

    code = generate_otp()

    AuthToken.query.filter_by(
        user_id=user.id,
        purpose=purpose
    ).delete()

    token = AuthToken(
        user_id=user.id,
        purpose=purpose,
        code_hash=generate_password_hash(code),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
    )

    db.session.add(token)
    db.session.commit()

    return code


def verify_otp(user, purpose, code):

    token = AuthToken.query.filter_by(
        user_id=user.id,
        purpose=purpose
    ).first()

    if not token:
        return False
    if token.attempts >= 5:
        return False
    token.attempts += 1
    expires_at = token.expires_at
    
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
        
    if datetime.now(timezone.utc) > expires_at:
        db.session.commit()
        return False

    if not check_password_hash(token.code_hash, code):
        db.session.commit()
        return False

    db.session.delete(token)
    db.session.commit()

    return True