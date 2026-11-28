import os, secrets

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel

app = FastAPI()

NAME = os.environ.get("SERVER_NAME", "app-1");

# Middleware will inject the server name in the header
@app.middleware("http")
async def say_which_server(request: Request, call_next):
	response = await call_next(request)
	response.headers["x-server"] = NAME
	return response

# Empty Sessions variable
SESSIONS: dict[str, str] = {}

# Pydantic model Login class
class Login(BaseModel):
	user: str

@app.post("/login")
def login(body: Login, response: Response):
	sid = secrets.token_hex(16)
	SESSIONS[sid] = body.user
	response.set_cookie("sid", sid, httponly=True)
	return {"user": body.user, "server": NAME}

@app.get("/me")
def me(request: Request):
	sid = request.cookies.get("sid", "")
	user = SESSIONS.get(sid)
	if user is None:
		raise HTTPException(401, "not logged in")
	return {"user": user, "server": NAME}

@app.get("/health")
def health(request: Request):
	return {"ok": True}