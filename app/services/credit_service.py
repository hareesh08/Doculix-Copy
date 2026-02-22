"""
Credit management service for handling credit operations.
"""
import logging
from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.crud.credit_transaction import (
    create_transaction,
    get_user_transactions,
    get_transactions_by_period
)
from app.crud.user import get_user_by_id, update_user_credits
from app.models.credit_transaction import TransactionType, CreditTransaction
from app.models.user import User

logger = logging.getLogger(__name__)


class CreditService:
    """Service for managing user credits and transactions."""
    
    @staticmethod
    async def check_sufficient_credits(
        db: AsyncSession,
        user_id: int,
        required_credits: int
    ) -> bool:
        """
        Check if user has sufficient credits.
        
        Args:
            db: Database session
            user_id: User ID
            required_credits: Number of credits required
            
        Returns:
            True if user has sufficient credits, False otherwise
        """
        user = await get_user_by_id(db, user_id)
        if not user:
            logger.warning(f"User not found: {user_id}")
            return False
        
        has_sufficient = user.credits >= required_credits
        logger.info(
            f"Credit check for user {user_id}: "
            f"required={required_credits}, available={user.credits}, "
            f"sufficient={has_sufficient}"
        )
        return has_sufficient
    
    @staticmethod
    async def deduct_credits(
        db: AsyncSession,
        user_id: int,
        amount: int,
        job_id: int = None,
        description: str = None
    ) -> CreditTransaction:
        """
        Deduct credits from user account atomically.
        
        This operation is atomic - either all changes succeed or all fail.
        
        Args:
            db: Database session
            user_id: User ID
            amount: Number of credits to deduct (positive value)
            job_id: Optional job ID associated with the deduction
            description: Optional description of the deduction
            
        Returns:
            Created credit transaction
            
        Raises:
            ValueError: If user not found or insufficient credits
            SQLAlchemyError: If database operation fails
        """
        if amount <= 0:
            raise ValueError("Deduction amount must be positive")
        
        try:
            # Get user with row-level lock to prevent race conditions
            user = await get_user_by_id(db, user_id)
            if not user:
                raise ValueError(f"User not found: {user_id}")
            
            # Check sufficient credits
            if user.credits < amount:
                logger.warning(
                    f"Insufficient credits for user {user_id}: "
                    f"required={amount}, available={user.credits}"
                )
                raise ValueError(
                    f"Insufficient credits. Required: {amount}, Available: {user.credits}"
                )
            
            # Calculate new balance
            new_balance = user.credits - amount
            
            # Update user credits
            user.credits = new_balance
            
            # Create transaction record (negative amount for deduction)
            transaction = await create_transaction(
                db=db,
                user_id=user_id,
                amount=-amount,  # Store as negative for deductions
                transaction_type=TransactionType.DEDUCTION,
                balance_after=new_balance,
                description=description or f"Credit deduction for job {job_id}" if job_id else "Credit deduction",
                job_id=job_id
            )
            
            # Commit is handled by the caller or database dependency
            logger.info(
                f"Credits deducted for user {user_id}: "
                f"amount={amount}, new_balance={new_balance}, "
                f"transaction_id={transaction.id}"
            )
            
            return transaction
            
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Database error during credit deduction: {e}")
            raise
    
    @staticmethod
    async def add_credits(
        db: AsyncSession,
        user_id: int,
        amount: int,
        transaction_type: TransactionType = TransactionType.ADMIN_ADJUSTMENT,
        description: str = None
    ) -> CreditTransaction:
        """
        Add credits to user account atomically.
        
        This operation is atomic - either all changes succeed or all fail.
        
        Args:
            db: Database session
            user_id: User ID
            amount: Number of credits to add (positive value)
            transaction_type: Type of transaction (default: ADMIN_ADJUSTMENT)
            description: Optional description of the addition
            
        Returns:
            Created credit transaction
            
        Raises:
            ValueError: If user not found or invalid amount
            SQLAlchemyError: If database operation fails
        """
        if amount <= 0:
            raise ValueError("Credit amount must be positive")
        
        try:
            # Get user
            user = await get_user_by_id(db, user_id)
            if not user:
                raise ValueError(f"User not found: {user_id}")
            
            # Calculate new balance
            new_balance = user.credits + amount
            
            # Update user credits
            user.credits = new_balance
            
            # Create transaction record (positive amount for additions)
            transaction = await create_transaction(
                db=db,
                user_id=user_id,
                amount=amount,
                transaction_type=transaction_type,
                balance_after=new_balance,
                description=description or f"Credit addition: {transaction_type.value}"
            )
            
            # Commit is handled by the caller or database dependency
            logger.info(
                f"Credits added for user {user_id}: "
                f"amount={amount}, new_balance={new_balance}, "
                f"type={transaction_type.value}, transaction_id={transaction.id}"
            )
            
            return transaction
            
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Database error during credit addition: {e}")
            raise
    
    @staticmethod
    async def get_balance(
        db: AsyncSession,
        user_id: int
    ) -> int:
        """
        Get user's current credit balance.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Current credit balance
            
        Raises:
            ValueError: If user not found
        """
        user = await get_user_by_id(db, user_id)
        if not user:
            raise ValueError(f"User not found: {user_id}")
        
        return user.credits
    
    @staticmethod
    async def get_transaction_history(
        db: AsyncSession,
        user_id: int,
        limit: int = 100,
        offset: int = 0
    ) -> List[CreditTransaction]:
        """
        Get user's credit transaction history.
        
        Args:
            db: Database session
            user_id: User ID
            limit: Maximum number of transactions to return
            offset: Number of transactions to skip
            
        Returns:
            List of credit transactions ordered by date (newest first)
        """
        transactions = await get_user_transactions(
            db=db,
            user_id=user_id,
            limit=limit,
            offset=offset
        )
        
        logger.info(
            f"Retrieved {len(transactions)} transactions for user {user_id}"
        )
        
        return transactions
    
    @staticmethod
    async def get_transactions_by_period(
        db: AsyncSession,
        user_id: int = None,
        start_date: datetime = None,
        end_date: datetime = None,
        transaction_type: TransactionType = None
    ) -> List[CreditTransaction]:
        """
        Get credit transactions filtered by period and criteria.
        
        Args:
            db: Database session
            user_id: Optional user ID to filter by
            start_date: Optional start date for filtering
            end_date: Optional end date for filtering
            transaction_type: Optional transaction type to filter by
            
        Returns:
            List of credit transactions matching the criteria
        """
        return await get_transactions_by_period(
            db=db,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type
        )
