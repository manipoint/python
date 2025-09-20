
from datetime import datetime, timedelta, timezone
from uuid import UUID
from typing import Annotated, Tuple
from fastapi import Depends, HTTPException, status
from passlib.context import CryptContext
import jwt
from jwt import InvalidTokenError
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.entitis.users import Users
from app.entitis.refresh_tokens import RefreshToken
from . import model
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from ..exceptions import AuthenticationError
from ..database.core import get_db
import logging
from dotenv import load_dotenv
import os, secrets, hashlib, uuid as uuidlib

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "CHANGE_ME")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS   = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "30"))
AUDIENCE = os.getenv("JWT_AUD", "wishme")
ISSUER   = os.getenv("JWT_ISS", "wishme-api")

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return bcrypt_context.hash(password)

def authenticate_user(email: str, password: str, db: Session) -> Users | bool:
    user = db.query(Users).filter(Users.email == email).first()
    if not user or not verify_password(password, user.password):
        logging.warning(f"Authentication failed for email: {email}")
        return False
    return user

def _now():
    return datetime.now(tz=timezone.utc)

def create_access_token(email: str, user_id: UUID, expires_delta: timedelta) -> str:
    now = _now()
    exp = now + expires_delta
    payload = {
        "sub": str(user_id),          # subject = user_id
        "email": email,               # include email for convenience
        "typ": "access",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "aud": AUDIENCE,
        "iss": ISSUER,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def _split_refresh(rt: str) -> tuple[str, str]:
    # we format refresh as "<rjwt>.<rawsecret>" – split at the LAST dot
    i = rt.rfind(".")
    if i <= 0:
        raise AuthenticationError("Malformed refresh token")
    return rt[:i], rt[i+1:]

def create_refresh_token(db: Session, user_id: UUID, email: str) -> str:
    jti = uuidlib.uuid4()
    raw = secrets.token_urlsafe(48)
    now = _now()
    exp = now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    rjwt = jwt.encode(
        {
            "sub": str(user_id),      # user_id
            "email": email,           # helpful during rotation
            "jti": str(jti),
            "typ": "refresh",
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
            "aud": AUDIENCE,
            "iss": ISSUER,
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    rec = RefreshToken(user_id=user_id, jti=jti, token_hash=_hash_token(raw), expires_at=exp)
    db.add(rec)
    db.commit()
    return f"{rjwt}.{raw}"

def verify_token(token: str) -> model.TokenData:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            audience=AUDIENCE,
            options={"require": ["exp", "iat"]},
        )
        if payload.get("typ") != "access":
            raise AuthenticationError("Invalid token type")
        return model.TokenData(user_id=payload.get("sub"))
    except InvalidTokenError as e:
        logging.warning(f"Token verification failed: {e}")
        raise AuthenticationError("Could not validate credentials")

def verify_and_rotate_refresh(db: Session, refresh_token: str) -> Tuple[str, str]:
    rjwt, raw = _split_refresh(refresh_token)
    try:
        payload = jwt.decode(
            rjwt,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            audience=AUDIENCE,
            options={"require": ["exp", "iat"]},
        )
    except InvalidTokenError:
        raise AuthenticationError("Invalid or expired refresh token")

    if payload.get("typ") != "refresh":
        raise AuthenticationError("Wrong token type")

    user_id = payload.get("sub")
    email   = payload.get("email")
    jti     = payload.get("jti")
    if not user_id or not jti:
        raise AuthenticationError("Invalid refresh payload")

    rec = db.query(RefreshToken).filter(RefreshToken.jti == uuidlib.UUID(jti)).one_or_none()
    if not rec or rec.revoked or rec.expires_at <= _now():
        raise AuthenticationError("Refresh token not active")

    if rec.token_hash != _hash_token(raw):
        rec.revoked = True
        db.commit()
        raise AuthenticationError("Refresh token mismatch")

    # rotate
    rec.revoked = True
    db.commit()

    # (optional) ensure email exists; if not in payload, fetch from DB:
    if not email:
      user = db.get(Users, UUID(user_id))
      if not user:
          raise AuthenticationError("User not found")
      email = user.email

    new_access  = create_access_token(email=email, user_id=UUID(user_id), expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    new_refresh = create_refresh_token(db, UUID(user_id), email)
    return new_access, new_refresh

def register_user(user: model.RegisterUserRequest, db: Session) -> Users:
    try:
        obj = Users(
            email=user.email,
            name=user.full_name,
            password=get_password_hash(user.password),
            dob=user.dob,
            phone=user.phone_number,
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or phone already in use")
    except Exception as e:
        db.rollback()
        logging.error(f"Error registering user: {e}")
        raise

def get_current_user(
    token: Annotated[str, Depends(oauth2_bearer)],
    db: Annotated[Session, Depends(get_db)],
) -> Users:
    logging.info("Validating access token")
    data = verify_token(token)
    if not data.user_id:
        raise AuthenticationError("Invalid token")
    user = db.get(Users, UUID(data.user_id))
    if not user:
        raise AuthenticationError("User not found")
    return user



def login_for_access_pair(form_data: OAuth2PasswordRequestForm, db: Session) -> model.TokenPair:
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise AuthenticationError()
    access = create_access_token(email=user.email, user_id=user.user_id, expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    refresh = create_refresh_token(db, user.user_id, user.email)
    return model.TokenPair(access_token=access, refresh_token=refresh, token_type="bearer")


CurrentUser = Annotated[Users, Depends(get_current_user)]


def revoke_refresh_token(db: Session, refresh_token: str, expected_user_id: UUID | None = None) -> None:
    try:
        rjwt, raw = _split_refresh(refresh_token)
        payload = jwt.decode(rjwt, SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["exp", "iat"]})
    except InvalidTokenError:
        return  # idempotent: treat as already revoked

    if payload.get("typ") != "refresh":
        return

    sub = payload.get("sub")
    jti = payload.get("jti")
    if not sub or not jti:
        return

    if expected_user_id is not None and str(expected_user_id) != str(sub):
        return  # not owned by current user

    rec = db.query(RefreshToken).filter(RefreshToken.jti == uuidlib.UUID(jti)).one_or_none()
    if not rec:
        return
    if rec.token_hash != _hash_token(raw):
        return

    if not rec.revoked:
        rec.revoked = True
        db.commit()

def revoke_all_refresh_tokens(db: Session, user_id: UUID) -> int:
    q = db.query(RefreshToken).filter(RefreshToken.user_id == user_id, RefreshToken.revoked.is_(False))
    updated = q.update({RefreshToken.revoked: True}, synchronize_session=False)
    db.commit()
    return updated
