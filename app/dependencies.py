import redis
from fastapi import Request, HTTPException, status
from .config import settings

# Initialize Redis connection
redis_conn = redis.Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=0, decode_responses=True)

# Rate limiting settings
RATE_LIMIT_PER_SECOND = 1  # requests per second
RATE_LIMIT_DURATION = 1  # in seconds

def rate_limit_per_user(request: Request):
    """
    A dependency that enforces a rate limit of 1 TPS per user_id.
    It uses the Fixed Window algorithm with Redis.
    """
    try:
        # We need to get the user_id from the request body.
        # This is a bit tricky for dependencies, so we'll read the cached body.
        body = request.state.body
        user_id = body.get("user_id")
        
        if user_id is None:
            # If user_id is not in the body, we let it pass
            # and let Pydantic validation handle it in the endpoint.
            return

        # Create a unique key for each user in Redis
        key = f"rate_limit:{user_id}"

        # Increment the count for the current window
        current_requests = redis_conn.incr(key)

        print(current_requests)

        # If this is the first request in the window, set an expiry
        if current_requests == 1:
            redis_conn.expire(key, RATE_LIMIT_DURATION)

        # If the count exceeds the limit, raise an exception
        if current_requests > RATE_LIMIT_PER_SECOND:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many requests for user {user_id}. Please wait a moment."
            )
    except AttributeError:
        # This might happen if the body is not JSON or not yet read.
        # It's safer to let the request proceed and be validated by the endpoint.
        print("AttributeError in rate limiting dependency, passing through.")
        pass
    except Exception as e:
        # If Redis is down or there's another issue, we might want to fail open or closed.
        # For this example, we'll raise a 500 error.
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Rate limiting error: {str(e)}"
        )