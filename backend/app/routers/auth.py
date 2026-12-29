from fastapi import APIRouter, Depends, HTTPException, Response

from ..config import settings
from ..repositories.activity import record
from ..repositories.users import User, users
from ..schemas import LoginIn, ProfileIn, RegisterIn, UserOut
from ..security import create_token, current_user, hasher

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def start_session(response: Response, user: User) -> User:
    # HttpOnly: page scripts cannot read the token.
    response.set_cookie("access_token", create_token(user), httponly=True,
                        samesite="lax", secure=settings.cookie_secure,
                        max_age=settings.token_minutes * 60)
    return user


@router.post("/register", response_model=UserOut, status_code=201)
def register(body: RegisterIn, response: Response):
    user = users.add(body.username, body.email, hasher.hash(body.password))
    if not user:
        raise HTTPException(409, "That email or username is already registered.")
    return start_session(response, user)


@router.post("/login", response_model=UserOut)
def login(body: LoginIn, response: Response):
    user = users.by_email(body.email)
    if not user or not hasher.verify(body.password, user.password_hash):
        raise HTTPException(401, "Email or password is incorrect.")
    record(user.id, "login", "Logged in")
    return start_session(response, user)


@router.post("/logout", status_code=204)
def logout(response: Response, user: User = Depends(current_user)):
    users.revoke_tokens(user.id)  # old tokens stop working, on every device
    response.delete_cookie("access_token")


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(body: ProfileIn, user: User = Depends(current_user)):
    updated = users.rename(user.id, body.username)  # only the username can change
    if not updated:
        raise HTTPException(409, "That username is taken.")
    return updated
