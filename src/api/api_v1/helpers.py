from typing import Annotated
from fastapi import Depends
from fastapi.responses import RedirectResponse


class CookieHelper:

    def _set_token_cookies(
        self,
        response: RedirectResponse,
        access_token: str,
        refresh_token: str,
        id_token: str,
        token_data: dict,
    ) -> None:
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
            max_age=token_data.get("expires_in", 3600),
        )
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
            max_age=token_data.get("refresh_expires_in", 2592000),
        )
        response.set_cookie(
            key="id_token",
            value=id_token,
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
            max_age=token_data.get("expires_in", 3600),
        )

    def delete_token_cookies(self, response: RedirectResponse) -> None:
        response.delete_cookie(
            key="access_token",
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
        )
        response.delete_cookie(
            key="id_token",
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
        )
        response.delete_cookie(
            key="refresh_token",
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
        )


async def get_cookie_helper() -> CookieHelper:
    return CookieHelper()


CookieHelperDep = Annotated[CookieHelper, Depends(get_cookie_helper)]
