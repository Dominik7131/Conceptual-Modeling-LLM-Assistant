"""The root page, which shows that the server runs."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

root_router = APIRouter(tags=["root"])


@root_router.get("/")
def index() -> HTMLResponse:
    return HTMLResponse("<p>LLM assistant server</p>")
