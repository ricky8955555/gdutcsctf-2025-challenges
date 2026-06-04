import base64
import random
import string
from collections import deque
from enum import IntEnum
from hashlib import md5
from pathlib import Path
from typing import Annotated, Any

from fastapi import Cookie, Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

BASE_PATH = Path(__file__).resolve().parent

ADMINISTRATOR_USERNAME = "0721demo"
ADMINISTRATOR_PASSWORD = "0721sUk1!"


class AuthorizationFailed(HTTPException):
    pass


class Permission(IntEnum):
    SUPERUSER = 0
    ADMINISTRATOR = 1
    GUEST = 2


class UserRequest(BaseModel):
    username: str
    password: str


class User(BaseModel):
    username: str
    password: str
    permission: Permission


superuser = User(
    username="root",
    password=(
        # fmt: off
        md5("".join(random.choices(string.ascii_letters + string.digits, k=6)).encode()).hexdigest()
        # fmt: on
    ),
    permission=Permission.SUPERUSER,
)
administrator = User(
    username=ADMINISTRATOR_USERNAME,
    password=md5(ADMINISTRATOR_PASSWORD.encode()).hexdigest(),
    permission=Permission.ADMINISTRATOR,
)
registered_users = deque[User](maxlen=30)


app = FastAPI(docs_url=None, redoc_url=None)

templates = Jinja2Templates(directory=BASE_PATH / "templates")


def get_users() -> list[User]:
    return [superuser, administrator, *registered_users]


def verify_user(username: str, password: str) -> User | None:
    user = next((user for user in get_users() if user.username == username), None)
    if user is None or user.password != password:
        return None
    return user


def create_token(username: str, password: str) -> str:
    user = verify_user(username, password)
    if user is None:
        raise AuthorizationFailed(status_code=400, detail="incorrect username or password.")
    username = base64.b64encode(username.encode()).decode()
    return f"{username}:{password}"


def authorize_user(token: str | None) -> User:
    exc = AuthorizationFailed(status_code=401, detail="invalid authentication credentials.")
    if not token:
        raise exc
    parts = token.split(":")
    if len(parts) != 2:
        raise exc
    username, password = parts
    username = base64.b64decode(username).decode()
    user = verify_user(username, password)
    if user is None:
        raise exc
    return user


def check_least_permission(user: User, permission: Permission) -> None:
    if user.permission > permission:
        raise AuthorizationFailed(status_code=403, detail="permission denied.")


@app.get("/")
async def root(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "index.html",
        {"username": ADMINISTRATOR_USERNAME, "password": ADMINISTRATOR_PASSWORD},
    )


@app.get("/login")
async def login_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "login.html")


@app.post("/login")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], request: Request):
    password = md5(form_data.password.encode()).hexdigest()
    try:
        token = create_token(form_data.username, password)
    except AuthorizationFailed as ex:
        return templates.TemplateResponse(
            request, "login.html", {"error": ex.detail}, status_code=ex.status_code
        )
    response = RedirectResponse("/dashboard", status_code=302)
    response.set_cookie(key="token", value=token)
    return response


@app.get("/register")
async def register_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "register.html")


@app.post("/register")
async def register(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], request: Request):
    username = form_data.username
    if any(user.username == username for user in get_users()):
        return templates.TemplateResponse(
            request,
            "register.html",
            {"error": f"user {username} exists."},
            status_code=400,
        )
    password = md5(form_data.password.encode()).hexdigest()
    user = User(username=username, password=password, permission=Permission.GUEST)
    registered_users.append(user)
    return RedirectResponse("/login", status_code=302)


@app.get("/dashboard")
async def dashboard(request: Request, token: Annotated[str | None, Cookie()] = None) -> Response:
    try:
        authorize_user(token)
    except AuthorizationFailed:
        return RedirectResponse("/login", status_code=302)
    return templates.TemplateResponse(request, "dashboard.html")


@app.get("/api/users")
async def users(
    token: Annotated[str | None, Cookie()] = None,
    fields: Annotated[set[str] | None, Query()] = None,
) -> list[dict[str, Any]]:
    user = authorize_user(token)
    check_least_permission(user, Permission.ADMINISTRATOR)
    fields = fields or {"username"}
    infos = [user.model_dump(include=fields) for user in get_users()]
    return infos


@app.get("/api/download")
async def download(path: str, token: Annotated[str | None, Cookie()] = None) -> FileResponse:
    user = authorize_user(token)
    check_least_permission(user, Permission.SUPERUSER)
    return FileResponse(path)
