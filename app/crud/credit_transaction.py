"""
CRUD operations for CreditTransaction model.
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from app.models.credit_transaction import CreditTransaction, TransactionType


async def create_transaction(
    db: AsyncSession,
    user_id: int,
    amount: int,
    transaction_type: TransactionType,
    balance_after: int,
    description: str = None,
    job_id: int = None
) -> CreditTransaction:
    """
    Create a new credit transaction.
    
    Args:
        db: Database session
        user_id: User ID
        amount: Transaction amount (positive for additions, negative for deductions)
        transaction_type: Type of transaction
        balance_after: User's credit balance after this transaction
        description: Optional description of the transaction
        job_id: Optional job ID associated with the transaction
        
    Returns:
        Created credit transaction instance
    """
    transaction = CreditTransaction(
        user_id=user_id,
        job_id=job_id,
        amount=amount,
        transaction_type=transaction_type,
        balance_after=balance_after,
        description=description
    )
    db.add(transaction)
    await db.flush()  # Flush to get the ID without committing
    await db.refresh(transaction)
    return transaction


async def get_transaction_by_id(
    db: AsyncSession,
    transaction_id: int
) -> Optional[CreditTransaction]:
    """
    Get credit transaction by ID.
    
    Args:
        db: Database session
        transaction_id: Transaction ID
        
    Returns:
        CreditTransaction instance or None if not found
    """
    result = await db.execute(
        select(CreditTransaction).where(CreditTransaction.id == transaction_id)
    )
    return result.scalar_one_or_none()


async def get_user_transactions(
    db: AsyncSession,
    user_id: int,
    limit: int = 100,
    offset: int = 0
) -> List[CreditTransaction]:
    """
    Get all credit transactions for a user.
    
    Args:
        db: Database session
        user_id: User ID
        limit: Maximum number of transactions to return
        offset: Number of transactions to skip
        
    Returns:
        List of credit transactions ordered by creation date (newest first)
    """
    result = await db.execute(
        select(CreditTransaction)
        .where(CreditTransaction.user_id == user_id)
        .order_by(CreditTransaction.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def get_transactions_by_period(
    db: AsyncSession,
    user_id: int = None,
    start_date: datetime = None,
    end_date: datetime = None,
    transaction_type: TransactionType = None
) -> List[CreditTransaction]:
    """
    Get credit transactions filtered by period and optional criteria.
    
    Args:
        db: Database session
        user_id: Optional user ID to filter by
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        transaction_type: Optional transaction type to filter by
        
    Returns:
        List of credit transactions matching the criteria
    """
    query = select(CreditTransaction)
    
    conditions = []
    
    if user_id is not None:
        conditions.append(CreditTransaction.user_id == user_id)
    
    if start_date is not None:
        conditions.append(CreditTransaction.created_at >= start_date)
    
    if end_date is not None:
        conditions.append(CreditTransaction.created_at <= end_date)
    
    if transaction_type is not None:
        conditions.append(CreditTransaction.transaction_type == transaction_type)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.order_by(CreditTransaction.created_at.desc())
    
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_total_credits_consumed(
    db: AsyncSession,
    start_date: datetime = None,
    end_date: datetime = None
) -> int:
    """
    Get total credits consumed (deductions) in a period.
    
    Args:
        db: Database session
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        
    Returns:
        Total credits consumed (absolute value of negative transactions)
    """
    transactions = await get_transactions_by_period(
        db=db,
        start_date=start_date,
        end_date=end_date,
        transaction_type=TransactionType.DEDUCTION
    )
    
    # Sum absolute values of deduction amounts (they are stored as negative)
    return sum(abs(t.amount) for t in transactions)
