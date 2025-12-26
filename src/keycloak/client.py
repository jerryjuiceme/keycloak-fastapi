import logging
import httpx
from fastapi import HTTPException
import jwt
from jwt import PyJWKClient

from src.config import settings

logger = logging.getLogger(__name__)


class KeycloakClient:
    def __init__(self, client: httpx.AsyncClient | None = None):
        self.client = client or httpx.AsyncClient()
        self.jwks_client = PyJWKClient(settings.jwks_url)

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

    async def refresh_token(self, refresh_token: str) -> dict:
        data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": settings.keycloak.client_id,
            "client_secret": settings.keycloak.client_secret,
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        try:
            response = await self.client.post(
                settings.token_url, data=data, headers=headers
            )
            if response.status_code != 200:
                # If refresh token is expired - raise 401 to trigger redirect to login
                raise HTTPException(status_code=401, detail="Refresh token expired")
            return response.json()
        except httpx.RequestError:
            raise HTTPException(status_code=500, detail="Keycloak unreachable")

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

    async def verify_token(self, token: str) -> dict | None:
        try:
            # PyJWT caches JWKs
            signing_key = self.jwks_client.get_signing_key_from_jwt(token)

            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience="account",
                options={"verify_exp": True, "verify_aud": False, "verify_iss": False},
            )
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired")
            raise  # raise the exception to trigger refresh
        except Exception as e:
            logger.error(f"Token verification failed: {e}")
            return None
