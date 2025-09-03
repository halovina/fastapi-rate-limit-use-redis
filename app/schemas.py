from pydantic import BaseModel, Field

# Schema untuk request body saat topup
class TopupRequest(BaseModel):
    user_id: int
    amount: int = Field(..., gt=0, description="Amount must be greater than zero")

# Schema untuk response sukses
class TopupResponse(BaseModel):
    message: str
    user_id: int
    new_balance: float

# Schema untuk response error
class ErrorResponse(BaseModel):
    detail: str