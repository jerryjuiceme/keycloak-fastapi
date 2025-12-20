import logging
from urllib.parse import urlencode

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from src.config import settings
from src.core.schemas.user import UserCreate, UserCreateWithID
from src.core.services import UserServiceDep

from .dependencies import KeycloakClientDep
from .helpers import CookieHelperDep

router = APIRouter(tags=["auth"])

logger = logging.getLogger(__name__)


@router.get("/login/callback", include_in_schema=False)
async def login_callback(
    keycloak: KeycloakClientDep,
    service: UserServiceDep,
    cookie_helper: CookieHelperDep,
    code: str | None = None,
    error: str | None = None,
    error_description: str | None = None,
) -> RedirectResponse:
    logger.warning(f"Callback triggered with code: {code[:10]}...")  # type: ignore
    logger.warning(f"Using redirect_uri: {settings.redirect_uri}")
    if error:
        logger.error(f"Keycloak error: {error}, description: {error_description}")
        raise HTTPException(status_code=401, detail="Authorization code is required")

    if not code:
        raise HTTPException(status_code=401, detail="Authorization code is required")

    try:
        token_data = await keycloak.get_tokens(code)
        access_token = token_data.get("access_token")
        refresh_token = token_data.get("refresh_token")
        id_token = token_data.get("id_token")

        if not access_token:
            raise HTTPException(status_code=401, detail="Access token not found")
        if not refresh_token:
            raise HTTPException(status_code=401, detail="Refresh token not found")
        if not id_token:
            raise HTTPException(status_code=401, detail="ID token not found")

        user_info = await keycloak.get_user_info(access_token)
        user_id = user_info.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="User ID not found")

        user = await service.get_user(user_id)
        if not user and isinstance(user_info, dict):
            user_info["id"] = user_info.pop("sub")

            await service.check_and_create_user(user_id, UserCreateWithID(**user_info))

        response = RedirectResponse(url="/protected")
        cookie_helper._set_token_cookies(
            response, access_token, refresh_token, id_token, token_data
        )
        logger.info(f"User {user_id} logged in successfully")
        return response

    except Exception as e:
        logger.error(f"Failed to get tokens: {str(e)}")
        raise HTTPException(status_code=500, detail="Authorization failed")


@router.get("/logout", include_in_schema=False)
async def logout(
    request: Request,
    cookie_helper: CookieHelperDep,
) -> RedirectResponse:
    id_token = request.cookies.get("id_token")
    params = {
        "client_id": settings.keycloak.client_id,
        "post_logout_redirect_uri": settings.base_url,
    }
    if id_token:
        params["id_token_hint"] = id_token

    keycloak_logout_url = f"{settings.logout_url}?{urlencode(params)}"
    response = RedirectResponse(url=keycloak_logout_url)
    cookie_helper.delete_token_cookies(response)
    return response
