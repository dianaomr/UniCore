
from app.core.security import create_access_token, verify_password
from app.repositories.user import UserRepository


class AuthService:

    def __init__(self, repository: UserRepository):
        self.repository = repository

    def authenticate(
        self,
        email: str,
        password: str,
    ) -> dict[str, str]:

        user = self.repository.get_by_email_for_auth(email)

        if user is None:
            raise ValueError("Invalid email or password")

        if not user["is_active"]:
            raise ValueError("Invalid email or password")

        if not verify_password(
            password,
            user["password_hash"],
        ):
            raise ValueError("Invalid email or password")

        access_token = create_access_token(
            subject=str(user["id"]),
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
        }
