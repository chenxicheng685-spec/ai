from starlette.responses import JSONResponse


class UTF8JSONResponse(JSONResponse):
    """JSON response with explicit UTF-8 charset for better client compatibility."""

    media_type = "application/json; charset=utf-8"

