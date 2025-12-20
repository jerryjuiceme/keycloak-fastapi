import logging
import httpx
from fastapi import HTTPException

from src.config import settings

logger = logging.getLogger(__name__)


class KeycloakClient:
    def __init__(self, client: httpx.AsyncClient | None = None):
        self.client = client or httpx.AsyncClient()

    async def get_tokens(self, code: str) -> dict:
        """Get tokens from Keycloak"""
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": settings.redirect_uri,
            "client_id": settings.keycloak.client_id,
            "client_secret": settings.keycloak.client_secret,
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        try:
            logger.warning(f"CALLBACK HIT, code={code}")
            response = await self.client.post(
                settings.token_url, data=data, headers=headers
            )
            if response.status_code != 200:
                raise HTTPException(
                    status_code=401, detail=f"Token request failed: {response.text}"
                )
            return response.json()
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=500, detail=f"Token exchange failed: {str(e)}"
            )

    async def get_user_info(self, token: str) -> dict:
        """Get user info from Keycloak"""
        headers = {"Authorization": f"Bearer {token}"}
        try:
            response = await self.client.get(settings.userinfo_url, headers=headers)
            if response.status_code != 200:
                raise HTTPException(
                    status_code=401, detail=f"Invalid access token: {response.text}"
                )
            return response.json()
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=500, detail=f"Keycloak request error: {str(e)}"
            )
