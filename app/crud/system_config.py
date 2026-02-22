"""
CRUD operations for SystemConfig model
"""
from typing import Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.system_config import SystemConfig


async def get_config(
    db: AsyncSession,
    config_key: str
) -> Optional[SystemConfig]:
    """Get system configuration by key"""
    query = select(SystemConfig).where(SystemConfig.config_key == config_key)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_all_config(
    db: AsyncSession
) -> Dict[str, str]:
    """Get all system configuration as key-value dict"""
    query = select(SystemConfig)
    result = await db.execute(query)
    configs = result.scalars().all()
    return {config.config_key: config.config_value for config in configs}


async def get_config_value(
    db: AsyncSession,
    config_key: str,
    default: str = None
) -> Optional[str]:
    """Get system configuration value by key with default"""
    config = await get_config(db, config_key)
    return config.config_value if config else default


async def set_config(
    db: AsyncSession,
    config_key: str,
    config_value: str,
    description: str = None
) -> SystemConfig:
    """Set or update system configuration"""
    config = await get_config(db, config_key)
    
    if config:
        # Update existing
        config.config_value = config_value
        if description:
            config.description = description
    else:
        # Create new
        config = SystemConfig(
            config_key=config_key,
            config_value=config_value,
            description=description
        )
        db.add(config)
    
    await db.commit()
    await db.refresh(config)
    return config


async def seed_default_configs(db: AsyncSession) -> None:
    """Seed default system configurations if they don't exist"""
    defaults = {
        "max_files_per_job": ("250", "Maximum number of files allowed per job"),
        "credit_per_page": ("1", "Credits charged per page (PDF) or per image"),
        "concurrent_jobs_limit": ("10", "Maximum number of jobs that can be processed concurrently"),
        "default_workspace_storage_limit": ("5368709120", "Default workspace storage limit in bytes (5GB)")
    }
    
    for key, (value, description) in defaults.items():
        existing = await get_config(db, key)
        if not existing:
            await set_config(db, key, value, description)
