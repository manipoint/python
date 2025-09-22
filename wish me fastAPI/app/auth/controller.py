# app/auth/controller.py
from typing import Annotated
from datetime import timedelta
from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import Response

from app.entitis.users import Users
from . import services, model
from app.users import services as user_services

from ..database.core import DbSession
from ..rate_limiting import limiter

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/", response_model=model.TokenPair, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/hour")
async def register_user(
    request: Request,
    payload: model.RegisterUserRequest,
    db: DbSession,
):
    user = services.register_user(payload, db)
    access_token = services.create_access_token(
        user.email, user.user_id,
        expires_delta=timedelta(minutes=services.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = services.create_refresh_token(db, user.user_id, user.email)
    return model.TokenPair(access_token=access_token, refresh_token=refresh_token, token_type="bearer")

@router.post("/token", response_model=model.TokenPair)
async def login_for_access_token(
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSession,
):
    return services.login_for_access_pair(form_data, db)

@router.post("/refresh", response_model=model.TokenPair)
def refresh_tokens(
    body: model.RefreshRequest,
    db: DbSession,
):
    access, refresh = services.verify_and_rotate_refresh(db, body.refresh_token)
    return model.TokenPair(access_token=access, refresh_token=refresh, token_type="bearer")

@router.get("/me")
def me(current_user: Annotated[Users, Depends(services.get_current_user)]):
    return {"id": str(current_user.user_id), "email": current_user.email, "name": current_user.name}

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    body: model.RefreshRequest,
    current_user: Annotated[Users, Depends(services.get_current_user)],
    db: DbSession,
):
    services.revoke_refresh_token(db, body.refresh_token, expected_user_id=current_user.user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
def logout_all(
    current_user: Annotated[Users, Depends(services.get_current_user)],
    db: DbSession,
):
    services.revoke_all_refresh_tokens(db, current_user.user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    password_change: model.PasswordUpdateRequest,
    current_user: Annotated[Users, Depends(services.get_current_user)],
    db: DbSession,
):
    user_services.update_user_password(current_user.user_id, password_change, db)
    return Response(status_code=status.HTTP_200_OK)
