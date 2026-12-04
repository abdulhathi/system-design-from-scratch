import os, secrets, db
import sessions

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel

app = FastAPI()
# Create the cart table in database.
db.setup()

NAME = os.environ.get("SERVER_NAME", "app-1");

# Middleware will inject the server name in the header
@app.middleware("http")
async def say_which_server(request: Request, call_next):
	response = await call_next(request)
	response.headers["x-server"] = NAME
	return response

# Empty Sessions variable
# SESSIONS: dict[str, str] = {}

# Pydantic model Login class
class Login(BaseModel):
	user: str

@app.post("/login")
def login(body: Login, response: Response):
	sid = secrets.token_hex(16)
	sessions.save(sid, body.user)
	# SESSIONS[sid] = body.user
	response.set_cookie("sid", sid, httponly=True)
	return {"user": body.user, "server": NAME}

def current_user(request: Request):
	sid = request.cookies.get("sid", "")
	print(sid)
	# user = SESSIONS.get(sid)
	user = sessions.user_of(sid)
	if user is None:
		raise HTTPException(401, "not logged in")
	return user

@app.get("/me")
def me(request: Request):
	return {"user": current_user(request), "server": NAME}

@app.get("/health")
def health(request: Request):
	return {"ok": True}

# Cart item
class CartItem(BaseModel):
	item: str

@app.post("/cart")
def add_to_cart(body: CartItem, request: Request):
	user = current_user(request)
	db.add_item(user, body.item)
	return {"user": user, "items": db.items(user), "server": NAME}

@app.get("/cart")
def cart(request: Request):
	user = current_user(request)
	return {"user": user, "items": db.items(user), "server": NAME}


@app.get("/quote")
def quote():
	total = sum(i * i % 7 for i in range(300_000))
	return {"quote": total, "server": NAME}