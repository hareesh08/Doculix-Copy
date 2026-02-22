"""
CRUD operations for User model.
"""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from app.models.user import User, UserRole


async def create_user(
    db: AsyncSession,
    email: str,
    password_hash: str,
    role: UserRole = UserRole.USER,
    credits: int = 0,
    workspace_storage_limit: int = 5 * 1024 * 1024 * 1024  # 5GB default
) -> User:
    """
    Create a new user.
    
    Args:
        db: Database session
        email: User email address
        password_hash: Hashed password
        role: User role (default: USER)
        credits: Initial credits (default: 0)
        workspace_storage_limit: Storage limit in bytes (default: 5GB)
        
    Returns:
        Created user instance
    """
    user = User(
        email=email,
        password_hash=password_hash,
        role=role,
        credits=credits,
        workspace_storage_limit=workspace_storage_limit,
        workspace_storage_used=0
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    """
    Get user by ID.
    
    Args:
        db: Database session
        user_id: User ID
        
    Returns:
        User instance or None if not found
    """
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """
    Get user by email address.
    
    Args:
        db: Database session
        email: User email address
        
    Returns:
        User instance or None if not found
    """
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def update_user_credits(
    db: AsyncSession,
    user_id: int,
    credits: int
) -> Optional[User]:
    """
    Update user's credit balance.
    
    Args:
        db: Database session
        user_id: User ID
        credits: New credit balance
        
    Returns:
        Updated user instance or None if not found
    """
    user = await get_user_by_id(db, user_id)
    if user:
        user.credits = credits
        await db.commit()
        await db.refresh(user)
    return user


async def update_user_storage(
    db: AsyncSession,
    user_id: int,
    storage_used: int
) -> Optional[User]:
    """
    Update user's workspace storage used.
    
    Args:
        db: Database session
        user_id: User ID
        storage_used: New storage used value in bytes
        
    Returns:
        Updated user instance or None if not found
    """
    user = await get_user_by_id(db, user_id)
    if user:
        user.workspace_storage_used = storage_used
        await db.commit()
        await db.refresh(user)
    return user


async def delete_user(db: AsyncSession, user_id: int) -> bool:
    """
    Delete user and cascade delete all related data.
    
    Args:
        db: Database session
        user_id: User ID
        
    Returns:
        True if user was deleted, False if not found
    """
    user = await get_user_by_id(db, user_id)
    if user:
        await db.delete(user)
        await db.commit()
        return True
    return False


async def get_all_users(db: AsyncSession) -> list[User]:
    """
    Get all users.
    
    Args:
        db: Database session
        
    Returns:
        List of all users
    """
    result = await db.execute(select(User))
    return list(result.scalars().all())


async def update_user_role(
    db: AsyncSession,
    user_id: int,
    role: UserRole
) -> Optional[User]:
    """
    Update user's role.
    
    Args:
        db: Database session
        user_id: User ID
        role: New role
        
    Returns:
        Updated user instance or None if not found
    """
    user = await get_user_by_id(db, user_id)
    if user:
        user.role = role
        await db.commit()
        await db.refresh(user)
    return user


async def update_workspace_limit(
    db: AsyncSession,
    user_id: int,
    storage_limit: int
) -> Optional[User]:
    """
    Update user's workspace storage limit.
    
    Args:
        db: Database session
        user_id: User ID
        storage_limit: New storage limit in bytes
        
    Returns:
        Updated user instance or None if not found
    """
    user = await get_user_by_id(db, user_id)
    if user:
        user.workspace_storage_limit = storage_limit
        await db.commit()
        await db.refresh(user)
    return user


async def update_user_email(
    db: AsyncSession,
    user_id: int,
    email: str
) -> Optional[User]:
    """
    Update user's email address.
    
    Args:
        db: Database session
        user_id: User ID
        email: New email address
        
    Returns:
        Updated user instance or None if not found
    """
    user = await get_user_by_id(db, user_id)
    if user:
        user.email = email
        await db.commit()
        await db.refresh(user)
    return user


async def update_user_password(
    db: AsyncSession,
    user_id: int,
    password_hash: str
) -> Optional[User]:
    """
    Update user's password hash.
    
    Args:
        db: Database session
        user_id: User ID
        password_hash: New password hash
        
    Returns:
        Updated user instance or None if not found
    """
    user = await get_user_by_id(db, user_id)
    if user:
        user.password_hash = password_hash
        await db.commit()
        await db.refresh(user)
    return user
