"""
CRUD operations for BillingRecord model.
"""
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from app.models.billing_record import BillingRecord, PaymentStatus


async def create_billing_record(
    db: AsyncSession,
    user_id: int,
    amount: Decimal,
    credits_purchased: int,
    payment_status: PaymentStatus = PaymentStatus.PENDING,
    payment_method: Optional[str] = None,
    transaction_id: Optional[str] = None
) -> BillingRecord:
    """
    Create a new billing record.
    
    Args:
        db: Database session
        user_id: User ID
        amount: Payment amount
        credits_purchased: Number of credits purchased
        payment_status: Payment status
        payment_method: Payment method used
        transaction_id: External transaction ID
        
    Returns:
        Created billing record instance
    """
    billing_record = BillingRecord(
        user_id=user_id,
        amount=amount,
        credits_purchased=credits_purchased,
        payment_status=payment_status,
        payment_method=payment_method,
        transaction_id=transaction_id
    )
    db.add(billing_record)
    await db.flush()
    await db.refresh(billing_record)
    return billing_record


async def get_billing_record_by_id(
    db: AsyncSession,
    record_id: int
) -> Optional[BillingRecord]:
    """
    Get billing record by ID.
    
    Args:
        db: Database session
        record_id: Billing record ID
        
    Returns:
        BillingRecord instance or None if not found
    """
    result = await db.execute(
        select(BillingRecord).where(BillingRecord.id == record_id)
    )
    return result.scalar_one_or_none()


async def get_billing_records(
    db: AsyncSession,
    user_id: Optional[int] = None,
    payment_status: Optional[PaymentStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 100,
    offset: int = 0
) -> List[BillingRecord]:
    """
    Get billing records with optional filters.
    
    Args:
        db: Database session
        user_id: Optional user ID to filter by
        payment_status: Optional payment status to filter by
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        limit: Maximum number of records to return
        offset: Number of records to skip
        
    Returns:
        List of billing records matching the criteria
    """
    query = select(BillingRecord)
    
    conditions = []
    
    if user_id is not None:
        conditions.append(BillingRecord.user_id == user_id)
    
    if payment_status is not None:
        conditions.append(BillingRecord.payment_status == payment_status)
    
    if start_date is not None:
        conditions.append(BillingRecord.created_at >= start_date)
    
    if end_date is not None:
        conditions.append(BillingRecord.created_at <= end_date)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.order_by(BillingRecord.created_at.desc()).limit(limit).offset(offset)
    
    result = await db.execute(query)
    return list(result.scalars().all())


async def calculate_total_revenue(
    db: AsyncSession,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> Decimal:
    """
    Calculate total revenue from completed billing records in a period.
    
    Args:
        db: Database session
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        
    Returns:
        Total revenue as Decimal
    """
    query = select(func.sum(BillingRecord.amount)).where(
        BillingRecord.payment_status == PaymentStatus.COMPLETED
    )
    
    conditions = [BillingRecord.payment_status == PaymentStatus.COMPLETED]
    
    if start_date is not None:
        conditions.append(BillingRecord.created_at >= start_date)
    
    if end_date is not None:
        conditions.append(BillingRecord.created_at <= end_date)
    
    query = select(func.sum(BillingRecord.amount)).where(and_(*conditions))
    
    result = await db.execute(query)
    total = result.scalar()
    
    return Decimal(total) if total is not None else Decimal("0.00")
