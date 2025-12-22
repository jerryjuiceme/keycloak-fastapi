import logging
from typing import Annotated
from fastapi import Depends, HTTPException, Request
from .helpers import CookieHelper, get_cookie_helper
from src.keycloak import KeycloakClient
from fastapi import Response
import jwt

logger = logging.getLogger(__name__)


# get token from cookie, None if not found
async def get_token_from_cookie(request: Request) -> str | None:
    return request.cookies.get("access_token")


# get keycloak client from app state
def get_keycloak_client(request: Request) -> KeycloakClient:
    return request.app.state.keycloak_client


async def get_current_user_deprecated(
    token: str = Depends(get_token_from_cookie),
    keycloak: KeycloakClient = Depends(get_keycloak_client),
) -> dict:
    if not token:
        # Token is not found, so we can catch it and redirect (Error Handler)
        raise HTTPException(status_code=401, detail="Unauthorized: No access token")

    try:
        user_info = await keycloak.get_user_info(token)
        return user_info
    except HTTPException:
        # Token is invalid, so we can catch it and redirect (Error Handler)
        raise HTTPException(status_code=401, detail="Invalid token")


async def get_current_user(
    request: Request,
    response: Response,
    keycloak: KeycloakClient = Depends(get_keycloak_client),
    cookie_helper: CookieHelper = Depends(get_cookie_helper),
) -> dict:
    access_token = request.cookies.get("access_token")
    refresh_token = request.cookies.get("refresh_token")

    if not access_token:
        if refresh_token:
            return await _refresh_flow(keycloak, refresh_token, response, cookie_helper)
        raise HTTPException(status_code=401, detail="No session")

    try:
        # Locally verify token
        payload = await keycloak.verify_token(access_token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload

    except jwt.ExpiredSignatureError:
        # If token is expired, try to refresh
        if refresh_token:
            logger.info("Access token expired, attempting refresh")
            return await _refresh_flow(keycloak, refresh_token, response, cookie_helper)
        raise HTTPException(status_code=401, detail="Token expired")


async def _refresh_flow(keycloak, refresh_token, response, cookie_helper):
    try:
        # Request new tokens
        token_data = await keycloak.refresh_token(refresh_token)

        # Set new cookies
        cookie_helper._set_token_cookies(
            response,
            token_data["access_token"],
            token_data["refresh_token"],
            token_data.get("id_token"),
            token_data,
        )

        # Decode token to return User info
        return await keycloak.verify_token(token_data["access_token"])
    except Exception:
        # If refresh token is expired - raise 401 to trigger redirect to login
        logger.warning("Refresh failed")
        raise HTTPException(status_code=401, detail="Session expired")


KeycloakClientDep = Annotated[KeycloakClient, Depends(get_keycloak_client)]
CurrentUserDep = Annotated[dict, Depends(get_current_user)]
