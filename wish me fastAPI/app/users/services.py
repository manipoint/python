from uuid import UUID
from fastapi import HTTPException
from sqlalchemy.orm import Session
from . import user_model
from app.entitis.users import Users
from app.exceptions import UserNotFoundError, PasswordMismatchError, InvalidPasswordError
from app.auth.services import verify_password, get_password_hash
import logging

def get_user_by_id(user_id: UUID, db: Session) -> Users:
    user = db.query(Users).filter(Users.user_id == user_id).first()
    if not user:
        logging.warning(f"User with id {user_id} not found")
        raise UserNotFoundError(user_id)
    logging.info(f"User with id {user_id} retrieved successfully")
    return user


def update_user_password(user_id: UUID, password_change: user_model.PasswordUpdateRequest, db: Session) -> None:
    try:
        user = get_user_by_id(user_id, db)

        if not verify_password(password_change.current_password, user.password):
            logging.warning(f"Invalid current password for user id {user_id}")
            raise InvalidPasswordError()
        if password_change.new_password != password_change.confirm_password:
            
            logging.warning(f"Password mismatch for user id {user_id}")
            raise PasswordMismatchError()
        user.password = get_password_hash(password_change.new_password)
        db.commit()
        logging.info(f"Password updated successfully for user id {user_id}")
    except UserNotFoundError as e:
        logging.error(f"Error updating password for user id {user_id}: {e}")
        raise
    except Exception as e:
        logging.error(f"Unexpected error updating password for user id {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")


def make_user_response(user: Users) -> user_model.UserResponse:
    return user_model.UserResponse.model_validate(user, from_attributes=True)
