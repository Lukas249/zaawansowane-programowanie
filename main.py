from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
import jwt
from sqlalchemy.orm import Session

from database import create_tables, get_db
from users_table import User as UserModel

create_tables()

app = FastAPI()

private_key = open("RSA", "r").read()
public_key = open("RSA.pub", "r").read()
algorithm = "RS256"
bearer = HTTPBearer(auto_error=False)


def get_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Bearer token required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            public_key,
            algorithms=[algorithm],
        )
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> None:
    payload = get_payload(credentials)

    if payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")


class LoginData(BaseModel):
    username: str
    password: str


class UserCreate(BaseModel):
    username: str
    password: str
    role: str


@app.post("/login")
def login(login_data: LoginData, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.username == login_data.username).first()

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    password = login_data.password.encode("utf-8")
    hashed_password = user.password.encode("utf-8")

    if not bcrypt.checkpw(password, hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.username,
        "role": user.role,
        "iat": now,
        "exp": now + timedelta(hours=1),
    }

    token = jwt.encode(payload, private_key, algorithm=algorithm)
    return {"access_token": token, "token_type": "bearer"}


@app.post("/users", status_code=201)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
):
    existing_user = db.query(UserModel).filter(UserModel.username == user_data.username).first()
    if existing_user is not None:
        raise HTTPException(status_code=409, detail="Username already exists")

    hashed_password = bcrypt.hashpw(
        user_data.password.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")

    user = UserModel(
        username=user_data.username,
        password=hashed_password,
        role=user_data.role
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"id": user.id, "username": user.username, "role": user.role}


@app.get("/user_details", status_code=200)
def user_details(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    payload = get_payload(credentials)
    return payload
