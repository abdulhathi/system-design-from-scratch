from http import HTTPMethod
import itertools
from http.cookiejar import CookieJar, DefaultCookiePolicy

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

app = FastAPI()

SERVERS = ["http://127.0.0.1:8101", "http://127.0.0.1:8102", "http://127.0.0.1:8103"] 

KEEP = {"content-type", "set-cookie", "x-server"}

turns = itertools.cycle(SERVERS)
NO_COOKIES = CookieJar(DefaultCookiePolicy(allowed_domains=[]))
client = httpx.AsyncClient(cookies=NO_COOKIES)

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def forward(path: str, request: Request):
	headers = {k:v for k,v in request.headers.items() if k != "host"}
	body = await request.body()
	for _ in SERVERS:
		server = next(turns)
		try:
			r = await client.request(
				request.method,
				f"{server}/{path}",
				params=request.query_params,
				headers=headers,
				content= body
			)
		except httpx.ConnectError:
			continue
		return Response(r.content, r.status_code, {k: v for k,v in r.headers.items() if k in KEEP})
	return JSONResponse({"error": "no server answered"}, status_code=502)


