"""
CRUD operations for api_keys table.
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import httpx
import logging

from app.models.api_key import APIKey, APIProvider
from app.core.security import encrypt_secret, decrypt_secret

logger = logging.getLogger(__name__)


async def create(
    db: AsyncSession,
    name: str,
    provider: APIProvider,
    api_key: str,
    endpoint_url: Optional[str] = None,
    is_active: bool = True
) -> APIKey:
    """
    Create a new API key.
    
    Args:
        db: Database session
        name: Name/description of the API key
        provider: Provider type (openai, anthropic, custom)
        api_key: The actual API key (will be encrypted)
        endpoint_url: Custom endpoint URL (for custom providers)
        is_active: Whether the key is active
        
    Returns:
        Created APIKey instance
    """
    encrypted_key = encrypt_secret(api_key)
    
    api_key_obj = APIKey(
        name=name,
        provider=provider,
        api_key_encrypted=encrypted_key,
        endpoint_url=endpoint_url,
        is_active=is_active
    )
    
    db.add(api_key_obj)
    await db.commit()
    await db.refresh(api_key_obj)
    
    return api_key_obj


async def get_by_id(db: AsyncSession, api_key_id: int) -> Optional[APIKey]:
    """
    Get API key by ID.
    
    Args:
        db: Database session
        api_key_id: ID of the API key
        
    Returns:
        APIKey instance or None
    """
    result = await db.execute(
        select(APIKey).where(APIKey.id == api_key_id)
    )
    return result.scalar_one_or_none()


async def get_all(db: AsyncSession) -> List[APIKey]:
    """
    Get all API keys.
    
    Args:
        db: Database session
        
    Returns:
        List of APIKey instances
    """
    result = await db.execute(select(APIKey))
    return result.scalars().all()


async def get_active_keys(db: AsyncSession) -> List[APIKey]:
    """
    Get all active API keys.
    
    Args:
        db: Database session
        
    Returns:
        List of active APIKey instances
    """
    result = await db.execute(
        select(APIKey).where(APIKey.is_active == True)
    )
    return result.scalars().all()


async def update_active_status(
    db: AsyncSession,
    api_key_id: int,
    is_active: bool
) -> Optional[APIKey]:
    """
    Update the active status of an API key.
    
    Args:
        db: Database session
        api_key_id: ID of the API key
        is_active: New active status
        
    Returns:
        Updated APIKey instance or None
    """
    api_key = await get_by_id(db, api_key_id)
    if not api_key:
        return None
    
    api_key.is_active = is_active
    await db.commit()
    await db.refresh(api_key)
    
    return api_key


async def delete(db: AsyncSession, api_key_id: int) -> bool:
    """
    Delete an API key.
    
    Args:
        db: Database session
        api_key_id: ID of the API key
        
    Returns:
        True if deleted, False if not found
    """
    api_key = await get_by_id(db, api_key_id)
    if not api_key:
        return False
    
    await db.delete(api_key)
    await db.commit()
    
    return True


def get_decrypted_key(api_key: APIKey) -> str:
    """
    Decrypt and return the API key value.
    
    Args:
        api_key: APIKey instance
        
    Returns:
        Decrypted API key string
    """
    return decrypt_secret(api_key.api_key_encrypted)


async def validate_api_key(
    provider: APIProvider,
    api_key: str,
    endpoint_url: Optional[str] = None
) -> bool:
    """
    Validate an API key by making a test request to the provider.
    
    Args:
        provider: Provider type (openai, anthropic, custom)
        api_key: The API key to validate
        endpoint_url: Custom endpoint URL (for custom providers)
        
    Returns:
        True if validation succeeds, False otherwise
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            if provider == APIProvider.OPENAI:
                # Test OpenAI API key with models endpoint
                response = await client.get(
                    "https://api.openai.com/v1/models",
                    headers={"Authorization": f"Bearer {api_key}"}
                )
                return response.status_code == 200
            
            elif provider == APIProvider.ANTHROPIC:
                # Test Anthropic API key with a minimal completion request
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json"
                    },
                    json={
                        "model": "claude-3-haiku-20240307",
                        "max_tokens": 1,
                        "messages": [{"role": "user", "content": "test"}]
                    }
                )
                return response.status_code in [200, 400]  # 400 is ok, means auth worked
            
            elif provider == APIProvider.CUSTOM:
                # For custom endpoints, just check if the endpoint is reachable
                if not endpoint_url:
                    logger.error("Custom provider requires endpoint_url")
                    return False
                
                # Try a simple GET or HEAD request to check if endpoint exists
                response = await client.get(
                    endpoint_url,
                    headers={"Authorization": f"Bearer {api_key}"}
                )
                # Accept any non-5xx response as valid (endpoint exists)
                return response.status_code < 500
            
            return False
    
    except httpx.TimeoutException:
        logger.error(f"Timeout validating {provider} API key")
        return False
    except httpx.RequestError as e:
        logger.error(f"Request error validating {provider} API key: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error validating {provider} API key: {e}")
        return False
