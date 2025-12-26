# FastAPI + Keycloak Integration Demo

This project demonstrates how to implement authentication and authorization for a FastAPI service using Keycloak. It includes a complete working example with a Notes application that showcases the integration patterns.

## Key Features

- **FastAPI + Keycloak Integration**: Full authentication flow using Keycloak API via httpx client
- **Notes Application**: Simple CRUD application demonstrating protected routes and user-specific data
- **Token Management**: AccessToken and RefreshToken implementation with JTI (JSON Token Identifier) storage for session management
- **Frontend**: Jinja2 templates with JavaScript and Bootstrap for responsive UI
- **Error Handling**: Redirect on authorization errors with proper error messages
- **Dockerized Infrastructure**: Keycloak and databases run via docker-compose for easy setup
- **Keycloak Configuration**: Script to automatically configure Keycloak realm and client settings

## Prerequisites

- Docker and docker-compose
- Python 3.10+
- UV (Python package manager)

## Setup Instructions

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd fastapi-keycloak
   ```

2. **Configure environment**:

   ```bash
   cp .env.template .env
   # Edit .env file with your specific configuration
   ```

3. **Start Keycloak and databases**:

   ```bash
   docker-compose up -d
   ```

4. **Configure Keycloak**:

   ```bash
   chmod +x seed/init_keycloak.sh
   ./seed/init_keycloak.sh
   ```

5. **Run the application**:
   ```bash
   uv run run.py
   ```

## Project Structure

```
fastapi-keycloak/
├── docker-compose.yml       # Keycloak and database services
├── run.py                   # Application entry point
├── seed/
│   ├── init_keycloak.sh     # Keycloak configuration script
│   └── init_keycloak.py     # Keycloak setup script
├── src/
│   ├── api/                 # API endpoints
│   ├── core/                # Core business logic
│   ├── keycloak/            # Keycloak integration
│   ├── pages/               # Web pages and templates
│   ├── static/              # Static files (JS, CSS)
│   └── templates/           # Jinja2 templates
└── themes/                  # Keycloak login themes
```

## Key Implementation Details

1. **Authentication Flow**:

   - OAuth2 with Keycloak as identity provider
   - JWT token validation
   - Session management using JTI

2. **Token Management**:

   - Access tokens with short expiration
   - Refresh tokens for obtaining new access tokens
   - Token revocation and session invalidation

3. **Security Features**:

   - Protected routes with role-based access control
   - CSRF protection
   - Secure cookie settings

4. **Frontend Integration**:
   - Jinja2 templates with user context
   - JavaScript for dynamic UI updates
   - Bootstrap for responsive design

## Usage

After starting the application, navigate to:

- http://localhost:8000 - Main application
- http://localhost:8080 - Keycloak admin console

Default credentials:

- Admin: admin/admin
- Regular user: user/password

## Screenshots

![Login Screen](static/login.png)
![App Screen](static/app.png)
