# app/infrastructure/security/bcrypt_password_hasher.py
from passlib.context import CryptContext

from app.domain.services.password_hasher import PasswordHasher

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _bcrypt_input(plain_password: str) -> bytes:
    """bcrypt solo usa los primeros 72 bytes; las versiones nuevas fallan si recibe más."""
    return plain_password.encode("utf-8")[:72]


class BcryptPasswordHasher(PasswordHasher):
    def hash(self, plain_password: str) -> str:
        return _pwd_context.hash(_bcrypt_input(plain_password))

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        return _pwd_context.verify(_bcrypt_input(plain_password), hashed_password)
