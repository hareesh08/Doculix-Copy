"""
Authentication API endpoints.
"""
from datetime import timedelta
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_token,
    hash_password,
    verify_password,
)
from app.core.deps import get_db, get_current_user
from app.crud.user import create_user, get_user_by_email, get_user_by_id
from app.models.user import User, UserRole
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    TokenRefresh,
    LogoutRequest,
)
from app.schemas.user import UserResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

# In-memory token blacklist for logout (in production, use Redis)
_token_blacklist: set[str] = set()


def _get_client_ip(request: Request) -> str:
    """Extract client IP address from request."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _is_token_blacklisted(token: str) -> bool:
    """Check if token is blacklisted."""
    return token in _token_blacklist


def _add_token_to_blacklist(token: str) -> None:
    """Add token to blacklist."""
    _token_blacklist.add(token)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with default settings (role=user, credits=0, workspace_storage_limit=5GB)"
)
async def register(
    request: Request,
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Register a new user.
    
    Creates a new user with:
    - role: "user" (default)
    - credits: 0 (default)
    - workspace_storage_limit: 5GB (default)
    
    Returns JWT access and refresh tokens upon successful registration.
    """
    client_ip = _get_client_ip(request)
    logger.info(f"Registration attempt for email: {user_data.email} from IP: {client_ip}")
    
    # Check if user already exists
    existing_user = await get_user_by_email(db, user_data.email)
    if existing_user:
        logger.warning(f"Registration failed - email already exists: {user_data.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists"
        )
    
    # Hash password and create user
    password_hash = hash_password(user_data.password)
    
    # Default values as per requirements: role="user", credits=0, workspace_storage_limit=5GB
    new_user = await create_user(
        db=db,
        email=user_data.email,
        password_hash=password_hash,
        role=UserRole.USER,
        credits=0,
        workspace_storage_limit=5 * 1024 * 1024 * 1024  # 5GB default
    )
    
    # Generate tokens
    token_data = {"sub": str(new_user.id), "email": new_user.email}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    logger.info(f"User registered successfully: {new_user.email} (ID: {new_user.id}) from IP: {client_ip}")
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="User login",
    description="Authenticate user and return JWT tokens"
)
async def login(
    request: Request,
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Login with email and password.
    
    Returns JWT access and refresh tokens upon successful authentication.
    Uses generic error messages to prevent email enumeration.
    """
    client_ip = _get_client_ip(request)
    logger.info(f"Login attempt for email: {user_data.email} from IP: {client_ip}")
    
    # Get user by email
    user = await get_user_by_email(db, user_data.email)
    
    # Generic error message to prevent email enumeration
    generic_error = "Invalid email or password"
    
    if not user:
        logger.warning(f"Login failed - user not found: {user_data.email} from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=generic_error,
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify password
    if not verify_password(user_data.password, user.password_hash):
        logger.warning(f"Login failed - invalid password for: {user_data.email} from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=generic_error,
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Generate tokens
    token_data = {"sub": str(user.id), "email": user.email}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    logger.info(f"User logged in successfully: {user.email} (ID: {user.id}) from IP: {client_ip}")
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post(
    "/login/form",
    response_model=TokenResponse,
    summary="OAuth2 compatible login",
    description="OAuth2 compatible token login for Swagger UI"
)
async def login_form(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    OAuth2 compatible token login for Swagger UI.
    
    Uses form data instead of JSON for OAuth2 compatibility.
    """
    client_ip = _get_client_ip(request)
    logger.info(f"OAuth2 login attempt for username: {form_data.username} from IP: {client_ip}")
    
    # Get user by email (username in OAuth2 terms)
    user = await get_user_by_email(db, form_data.username)
    
    generic_error = "Invalid email or password"
    
    if not user:
        logger.warning(f"OAuth2 login failed - user not found: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=generic_error,
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not verify_password(form_data.password, user.password_hash):
        logger.warning(f"OAuth2 login failed - invalid password for: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=generic_error,
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token_data = {"sub": str(user.id), "email": user.email}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    logger.info(f"OAuth2 login successful: {user.email} (ID: {user.id})")
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Exchange a valid refresh token for a new access token"
)
async def refresh_token(
    request: Request,
    token_data: TokenRefresh,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Refresh access token using a valid refresh token.
    
    Returns new access and refresh tokens.
    Invalidates the old refresh token to prevent reuse.
    """
    client_ip = _get_client_ip(request)
    
    # Check if token is blacklisted
    if _is_token_blacklisted(token_data.refresh_token):
        logger.warning(f"Refresh token rejected - token blacklisted from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been invalidated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # Verify refresh token
        payload = verify_token(token_data.refresh_token, token_type="refresh")
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Get user
        user = await get_user_by_id(db, int(user_id))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Blacklist old refresh token to prevent reuse
        _add_token_to_blacklist(token_data.refresh_token)
        
        # Generate new tokens
        new_token_data = {"sub": str(user.id), "email": user.email}
        access_token = create_access_token(new_token_data)
        refresh_token = create_refresh_token(new_token_data)
        
        logger.info(f"Token refreshed for user: {user.email} (ID: {user.id}) from IP: {client_ip}")
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
        
    except JWTError as e:
        logger.warning(f"Token refresh failed: {str(e)} from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="User logout",
    description="Invalidate the current session tokens"
)
async def logout(
    request: Request,
    logout_data: LogoutRequest,
    current_user: User = Depends(get_current_user)
) -> dict:
    """
    Logout user and invalidate tokens.
    
    Adds the refresh token to a blacklist to prevent reuse.
    The access token will expire naturally based on its expiration time.
    """
    client_ip = _get_client_ip(request)
    
    # Blacklist refresh token if provided
    if logout_data.refresh_token:
        _add_token_to_blacklist(logout_data.refresh_token)
    
    logger.info(f"User logged out: {current_user.email} (ID: {current_user.id}) from IP: {client_ip}")
    
    return {
        "message": "Successfully logged out",
        "detail": "Your session has been invalidated"
    }


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get the currently authenticated user's information"
)
async def get_me(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Get current authenticated user.
    
    Returns the user information for the authenticated user.
    """
    return UserResponse.model_validate(current_user)