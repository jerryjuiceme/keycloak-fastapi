#!/usr/bin/env python3
"""
Keycloak initialization script using httpx.
Sets up realm and client for development.
"""

import httpx
import time
import sys
import argparse
import os
from dotenv import load_dotenv


load_dotenv()
REALM = os.environ["APP_CONFIG__KEYCLOAK__REALM"]
CLIENT_ID = os.environ["APP_CONFIG__KEYCLOAK__CLIENT_ID"]
CLIENT_SECRET = os.environ["APP_CONFIG__KEYCLOAK__CLIENT_SECRET"]
LOGIN_THEME = os.environ.get("APP_CONFIG__KEYCLOAK__LOGIN_THEME", "hype-notes")
BASE_URL = os.environ.get("APP_CONFIG__BASE_URL", "http://localhost:8000").rstrip("/")


class KeycloakInitializer:
    def __init__(self, server_url: str):
        self.server_url = server_url.rstrip("/")
        self.admin_username = "admin"
        self.admin_password = "admin"
        self.access_token = None
        self.client = httpx.Client(timeout=10.0)

    def wait_for_keycloak(self) -> bool:
        print(f"Waiting for Keycloak at {self.server_url}...")
        for _ in range(30):
            try:
                if self.client.get(f"{self.server_url}/health/live").status_code == 200:
                    print("Keycloak is ready!")
                    return True
            except httpx.RequestError:
                pass
            time.sleep(5)
        return False

    def get_admin_token(self) -> bool:
        url = f"{self.server_url}/realms/master/protocol/openid-connect/token"
        data = {
            "grant_type": "password",
            "client_id": "admin-cli",
            "username": self.admin_username,
            "password": self.admin_password,
        }
        try:
            res = self.client.post(url, data=data)
            res.raise_for_status()
            self.access_token = res.json()["access_token"]
            return True
        except Exception as e:
            print(f"Auth failed: {e}")
            return False

    def create_realm(self) -> bool:
        url = f"{self.server_url}/admin/realms"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        realm_data = {
            "realm": REALM,
            "enabled": True,
            "displayName": "FastAPI Development Realm",
            "loginTheme": LOGIN_THEME,
            "registrationAllowed": True,  # Registration is enabled
            "registrationEmailAsUsername": False,
            "rememberMe": True,  # 'Remember Me' is enabled
            "verifyEmail": False,  # disable for development
            "resetPasswordAllowed": False,  # Disable 'Forgot Password'
            "editUsernameAllowed": False,
        }

        try:
            check = self.client.get(f"{url}/{REALM}", headers=headers)
            if check.status_code == 200:
                print(f"Realm '{REALM}' exists. Updating theme...")
                self.client.put(
                    f"{url}/{REALM}", headers=headers, json={"loginTheme": LOGIN_THEME}
                )
                return True

            self.client.post(url, headers=headers, json=realm_data).raise_for_status()
            print(f"Realm '{REALM}' created.")
            return True
        except Exception as e:
            print(f"Realm error: {e}")
            return False

    def create_client(self) -> bool:
        url = f"{self.server_url}/admin/realms/{REALM}/clients"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        # Constructing specific URIs
        callback_uri = f"{BASE_URL}/api/v1/login/callback"

        client_data = {
            "clientId": CLIENT_ID,
            "name": "FastAPI Application",
            "enabled": True,
            "serviceAccountsEnabled": True,
            "clientAuthenticatorType": "client-secret",
            "secret": CLIENT_SECRET,
            "rootUrl": BASE_URL,
            "baseUrl": BASE_URL,
            "adminUrl": BASE_URL,
            "redirectUris": [callback_uri],
            "webOrigins": ["*"],  # Allows CORS from base URL
            "attributes": {
                "login_theme": LOGIN_THEME,
                "post.logout.redirect.uris": f"{BASE_URL}/*",  # Valid post logout redirect
                "display.on.consent.screen": "false",
            },
            "standardFlowEnabled": True,
            "directAccessGrantsEnabled": True,
        }

        try:
            # Check if exists
            res = self.client.get(f"{url}?clientId={CLIENT_ID}", headers=headers)
            if res.status_code == 200 and res.json():
                print(f"Client '{CLIENT_ID}' exists. Updating configuration...")
                internal_id = res.json()[0]["id"]
                self.client.put(
                    f"{url}/{internal_id}", headers=headers, json=client_data
                ).raise_for_status()
                return True

            # Create new
            self.client.post(url, headers=headers, json=client_data).raise_for_status()
            print(f"Client '{CLIENT_ID}' created with all URIs.")
            return True
        except Exception as e:
            print(f"Client error: {e}")
            return False

    def run(self):
        if self.wait_for_keycloak() and self.get_admin_token():
            if self.create_realm() and self.create_client():
                print("Initialization completed successfully!")
                return
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8080")
    args = parser.parse_args()
    KeycloakInitializer(server_url=args.url).run()
