import mimetypes
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parent.parent


async def app(scope, receive, send):
    if scope["type"] != "http":
        return

    path = unquote(scope["path"]).lstrip("/")
    requested = ROOT / (path or "index.html")

    try:
        requested = requested.resolve()
        requested.relative_to(ROOT.resolve())
    except (OSError, ValueError):
        await _send(send, 403, b"Forbidden", "text/plain; charset=utf-8")
        return

    if not requested.is_file():
        await _send(send, 404, b"Not Found", "text/plain; charset=utf-8")
        return

    content = requested.read_bytes()
    content_type = mimetypes.guess_type(requested.name)[0] or "application/octet-stream"
    await _send(send, 200, content, content_type)


async def _send(send, status, body, content_type):
    await send({
        "type": "http.response.start",
        "status": status,
        "headers": [
            [b"content-type", content_type.encode("ascii")],
            [b"cache-control", b"public, max-age=300"],
        ],
    })
    await send({
        "type": "http.response.body",
        "body": body,
    })
