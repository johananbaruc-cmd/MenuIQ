from pydantic import BaseModel
from typing import Optional

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenPayload(BaseModel):
    sub: str  # email del usuario
    exp: Optional[int] = None
    user_id: str
    restaurant_id: str
    role: str

class RefreshToken(BaseModel):
    refresh_token: str