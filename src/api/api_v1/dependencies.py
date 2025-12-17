from fastapi import Depends, HTTPException, Request


# get token from cookie, None if not found
async def get_token_from_cookie(request: Request) -> str | None:
    return request.cookies.get("access_token")
