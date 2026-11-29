from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)


def current_user(token: str | None = Depends(oauth2_scheme),
                db: Session = Depends(get_db)) -> User | None:
    if not token:
        return None
    try:
        data = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        user = db.query(User).filter(User.id == data.get("sub")).first()
        return user
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid authentication token")
