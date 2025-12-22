#!/usr/bin/env python3
"""
Keycloak initialization script using httpx.
Sets up realm and client for development.
"""

import httpx
import time
import sys
import argparse


class KeycloakInitializer:
    """Initialize Keycloak with Realm and Client configuration."""

    def __init__(self, server_url: str):
        self.server_url = server_url.rstrip("/")
        self.admin_username = "admin"
        self.admin_password = "admin"
        self.realm_name = "fastapi-keycloak"
        self.client_id = "fastapi-client"
        self.access_token = None
        # Using httpx Client for connection pooling
        self.client = httpx.Client(timeout=10.0)

    def wait_for_keycloak(self, max_attempts: int = 30) -> bool:
        """Wait until Keycloak server is reachable."""
        print(f"Waiting for Keycloak at {self.server_url}...")

        for attempt in range(max_attempts):
            try:
                response = self.client.get(f"{self.server_url}/health/live")
                # Keycloak returns 200 for health checks
                if response.status_code == 200:
                    print("Keycloak is ready!")
                    return True
            except httpx.RequestError:
                pass

            print(f"Attempt {attempt + 1}/{max_attempts} - Keycloak not ready yet...")
            time.sleep(5)

        print("Keycloak failed to start within timeout period")
        return False

    def get_admin_token(self) -> bool:
        """Obtain admin access token from master realm."""
        url = f"{self.server_url}/realms/master/protocol/openid-connect/token"
        data = {
            "grant_type": "password",
            "client_id": "admin-cli",
            "username": self.admin_username,
            "password": self.admin_password,
        }

        try:
            response = self.client.post(url, data=data)
            response.raise_for_status()

            self.access_token = response.json()["access_token"]
            print("Admin token obtained successfully")
            return True
        except httpx.HTTPStatusError as e:
            print(f"Failed to get admin token: {e.response.text}")
            return False
        except Exception as e:
            print(f"An error occurred while getting token: {e}")
            return False

    def create_realm(self) -> bool:
        """Create the realm if it doesn't exist."""
        url = f"{self.server_url}/admin/realms"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        realm_data = {
            "realm": self.realm_name,
            "enabled": True,
            "displayName": "FastAPI Development Realm",
        }

        try:
            # Check if realm already exists
            check_url = f"{url}/{self.realm_name}"
            check_res = self.client.get(check_url, headers=headers)

            if check_res.status_code == 200:
                print(f"Realm '{self.realm_name}' already exists")
                return True

            # Create new realm
            response = self.client.post(url, headers=headers, json=realm_data)
            response.raise_for_status()
            print(f"Realm '{self.realm_name}' created successfully")
            return True
        except Exception as e:
            print(f"Failed to create realm: {e}")
            return False

    def create_client(self) -> bool:
        """Create the FastAPI client within the specified realm."""
        url = f"{self.server_url}/admin/realms/{self.realm_name}/clients"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        client_data = {
            "clientId": self.client_id,
            "name": "FastAPI Application",
            "enabled": True,
            "publicClient": False,
            "standardFlowEnabled": True,
            "directAccessGrantsEnabled": True,
            "serviceAccountsEnabled": True,
            "clientAuthenticatorType": "client-secret",
            "secret": "your-client-secret",  # Change this in production
            "redirectUris": ["*"],
            "webOrigins": ["*"],
        }

        try:
            # Check if client exists
            check_res = self.client.get(
                f"{url}?clientId={self.client_id}", headers=headers
            )
            if check_res.status_code == 200 and check_res.json():
                print(f"Client '{self.client_id}' already exists")
                return True

            # Create client
            response = self.client.post(url, headers=headers, json=client_data)
            response.raise_for_status()
            print(f"Client '{self.client_id}' created successfully")
            return True
        except Exception as e:
            print(f"Failed to create client: {e}")
            return False

    def run(self):
        """Execute initialization sequence."""
        if not self.wait_for_keycloak():
            sys.exit(1)

        if not self.get_admin_token():
            sys.exit(1)

        if not self.create_realm():
            sys.exit(1)

        if not self.create_client():
            sys.exit(1)

        print("Keycloak initialization finished!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Keycloak Initializer")
    parser.add_argument(
        "--url", default="http://localhost:8080", help="Keycloak server URL"
    )
    args = parser.parse_args()

    initializer = KeycloakInitializer(server_url=args.url)
    initializer.run()
