"""
Pydantic schemas for credit management endpoints.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.models.credit_transaction import TransactionType


class CreditTransactionResponse(BaseModel):
    """Schema for credit transaction response."""
    id: int = Field(..., description="Transaction ID")
    user_id: int = Field(..., description="User ID")
    job_id: Optional[int] = Field(None, description="Associated job ID")
    amount: int = Field(..., description="Transaction amount (positive for additions, negative for deductions)")
    transaction_type: TransactionType = Field(..., description="Type of transaction")
    balance_after: int = Field(..., description="Credit balance after this transaction")
    description: Optional[str] = Field(None, description="Transaction description")
    created_at: datetime = Field(..., description="Transaction timestamp")
    
    class Config:
        from_attributes = True


class CreditBalanceResponse(BaseModel):
    """Schema for credit balance response."""
    credits: int = Field(..., description="Current credit balance")
    message: str = Field(..., description="Status message")


class CreditHistoryResponse(BaseModel):
    """Schema for credit transaction history response."""
    credits: int = Field(..., description="Current credit balance")
    transactions: list[CreditTransactionResponse] = Field(..., description="List of credit transactions")
    total_transactions: int = Field(..., description="Total number of transactions")
    limit: int = Field(..., description="Number of transactions returned")
    offset: int = Field(..., description="Number of transactions skipped")


class AddCreditsRequest(BaseModel):
    """Schema for admin adding credits to user."""
    amount: int = Field(..., gt=0, description="Number of credits to add (must be positive)")
    description: Optional[str] = Field(None, description="Optional description for the transaction")


class AddCreditsResponse(BaseModel):
    """Schema for add credits response."""
    message: str = Field(..., description="Success message")
    transaction: CreditTransactionResponse = Field(..., description="Created transaction")
    new_balance: int = Field(..., description="User's new credit balance")
