from typing import Annotated
from fastapi import Depends, HTTPException, Request
from src.keycloak import KeycloakClient


# get token from cookie, None if not found
async def get_token_from_cookie(request: Request) -> str | None:
    return request.cookies.get("access_token")


# get keycloak client from app state
def get_keycloak_client(request: Request) -> KeycloakClient:
    return request.app.state.keycloak_client


async def get_current_user(
    token: str = Depends(get_token_from_cookie),
    keycloak: KeycloakClient = Depends(get_keycloak_client),
) -> dict:
    if not token:
        # Token is not found, so we can catch it and redirect (Error Handler)
        raise HTTPException(status_code=401, detail="Unauthorized: No access token")

    try:
        user_info = await keycloak.get_user_info(token)
        print(user_info)
        return user_info
    except HTTPException:
        # Token is invalid, so we can catch it and redirect (Error Handler)
        raise HTTPException(status_code=401, detail="Invalid token")


KeycloakClientDep = Annotated[KeycloakClient, Depends(get_keycloak_client)]
CurrentUserDep = Annotated[dict, Depends(get_current_user)]
