from http import HTTPMethod
import itertools
from http.cookiejar import CookieJar, DefaultCookiePolicy

import httpx
from fastapi import FastAPI, Request, Response

app = FastAPI()

SERVERS = ["http://127.0.0.1:8101", "http://127.0.0.1:8102", "http://127.0.0.1:8103"] 

KEEP = {"content-type", "set-cookie", "x-server"}

turns = itertools.cycle(SERVERS)
NO_COOKIES = CookieJar(DefaultCookiePolicy(allowed_domains=[]))
client = httpx.AsyncClient(cookies=NO_COOKIES)

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def forward(path: str, request: Request):
	headers = {k:v for k,v in request.headers.items() if k != "host"}
	server = next(turns)
	r = await client.request(
		request.method,
		f"{server}/{path}",
		params=request.query_params,
		headers=headers,
		content= await request.body()
	)
	return Response(r.content, r.status_code, {k: v for k,v in r.headers.items() if k in KEEP})


