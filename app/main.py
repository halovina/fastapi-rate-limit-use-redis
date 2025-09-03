from fastapi import FastAPI, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
import json

from . import crud, models, schemas
from .database import engine, get_db
from .dependencies import rate_limit_per_user

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Topup Saldo Microservice",
    description="A microservice to handle user balance topups with rate limiting."
)


# Middleware to cache the request body. This is needed so our dependency can read it.
@app.middleware("http")
async def cache_request_body(request: Request, call_next):
    body = await request.body()
    # Store the body in the request state so dependencies can access it
    async def receive():
        return {"type": "http.request", "body": body}
    request.state.body = json.loads(body) if body else {}
    # Re-create the request with the original body for the endpoint to use
    new_request = Request(request.scope, receive)
    response = await call_next(new_request)
    return response


@app.post(
    "/topup", 
    response_model=schemas.TopupResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_per_user)] # Here we apply the rate limiter!
)
def topup_saldo(
    topup_data: schemas.TopupRequest, 
    db: Session = Depends(get_db)
):
    """
    Handles a user's balance top-up request.

    - **user_id**: The ID of the user to top up.
    - **amount**: The amount to add to the balance.

    This endpoint is rate-limited to 1 request per second per user.
    """
    # 1. Check if user exists
    user = crud.get_user(db, user_id=topup_data.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {topup_data.user_id} not found."
        )

    # 2. Perform the balance update and create a transaction record
    # In a real-world scenario, you'd wrap this in a transaction block
    try:
        updated_user = crud.update_user_balance(db, user=user, amount=topup_data.amount)
        crud.create_transaction(db, user_id=user.id, amount=topup_data.amount, status="SUCCESS")
    except Exception as e:
        # If something goes wrong, log the error and create a failed transaction record
        db.rollback()
        crud.create_transaction(db, user_id=user.id, amount=topup_data.amount, status="FAILED")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during the transaction: {str(e)}"
        )

    # 3. Return success response
    return schemas.TopupResponse(
        message="Top-up successful",
        user_id=updated_user.id,
        new_balance=updated_user.balance
    )


@app.get("/")
def read_root():
    return {"status": "Topup service is running"}