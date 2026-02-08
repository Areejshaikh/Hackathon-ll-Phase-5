from typing import Optional
<<<<<<< HEAD
from sqlmodel import Session, select
from src.models.user import User
from src.database.session import get_session
=======
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from src.models.user import User
>>>>>>> 182b153 (phase-4)


class UserService:
    """
    Service class to handle user-related operations, including fetching user information
    for personalized greetings.
    """

<<<<<<< HEAD
    def get_user_by_id(self, user_id: str, db_session: Session) -> Optional[User]:
=======
    async def get_user_by_id(self, user_id: str, db_session: AsyncSession) -> Optional[User]:
>>>>>>> 182b153 (phase-4)
        """
        Retrieve a user by their ID from the database

        Args:
            user_id (str): The ID of the user to retrieve
<<<<<<< HEAD
            db_session (Session): Database session to use for the query
=======
            db_session (AsyncSession): Database session to use for the query
>>>>>>> 182b153 (phase-4)

        Returns:
            User: The user object if found, None otherwise
        """
        statement = select(User).where(User.id == user_id)
<<<<<<< HEAD
        user = db_session.exec(statement).first()
        return user

    def get_user_full_name(self, user_id: str, db_session: Session) -> Optional[str]:
=======
        result = await db_session.execute(statement)
        user = result.scalar_one_or_none()
        return user

    async def get_user_full_name(self, user_id: str, db_session: AsyncSession) -> Optional[str]:
>>>>>>> 182b153 (phase-4)
        """
        Get the full name of a user by their ID

        Args:
            user_id (str): The ID of the user
<<<<<<< HEAD
            db_session (Session): Database session to use for the query
=======
            db_session (AsyncSession): Database session to use for the query
>>>>>>> 182b153 (phase-4)

        Returns:
            str: The user's full name if available, None otherwise
        """
<<<<<<< HEAD
        user = self.get_user_by_id(user_id, db_session)
=======
        user = await self.get_user_by_id(user_id, db_session)
>>>>>>> 182b153 (phase-4)
        if user:
            # Combine first name and last name if available, otherwise use email or username
            full_name_parts = []
            if hasattr(user, 'first_name') and user.first_name:
                full_name_parts.append(user.first_name)
            if hasattr(user, 'last_name') and user.last_name:
                full_name_parts.append(user.last_name)

            if full_name_parts:
                return " ".join(full_name_parts)
            elif hasattr(user, 'name') and user.name:
                return user.name
            else:
                return user.email.split('@')[0]  # Use part of email before @ as name
        return None

<<<<<<< HEAD
    def get_user_email(self, user_id: str, db_session: Session) -> Optional[str]:
=======
    async def get_user_email(self, user_id: str, db_session: AsyncSession) -> Optional[str]:
>>>>>>> 182b153 (phase-4)
        """
        Get the email of a user by their ID

        Args:
            user_id (str): The ID of the user
<<<<<<< HEAD
            db_session (Session): Database session to use for the query
=======
            db_session (AsyncSession): Database session to use for the query
>>>>>>> 182b153 (phase-4)

        Returns:
            str: The user's email if available, None otherwise
        """
<<<<<<< HEAD
        user = self.get_user_by_id(user_id, db_session)
=======
        user = await self.get_user_by_id(user_id, db_session)
>>>>>>> 182b153 (phase-4)
        if user:
            return user.email
        return None

<<<<<<< HEAD
    def get_personalized_greeting(self, user_id: str, db_session: Session) -> str:
=======
    async def get_personalized_greeting(self, user_id: str, db_session: AsyncSession) -> str:
>>>>>>> 182b153 (phase-4)
        """
        Generate a personalized greeting for the user

        Args:
            user_id (str): The ID of the user
<<<<<<< HEAD
            db_session (Session): Database session to use for the query
=======
            db_session (AsyncSession): Database session to use for the query
>>>>>>> 182b153 (phase-4)

        Returns:
            str: A personalized greeting in the format "Hi [name] ([email])"
        """
<<<<<<< HEAD
        name = self.get_user_full_name(user_id, db_session)
        email = self.get_user_email(user_id, db_session)
=======
        name = await self.get_user_full_name(user_id, db_session)
        email = await self.get_user_email(user_id, db_session)
>>>>>>> 182b153 (phase-4)

        if name and email:
            return f"Hi {name} ({email})"
        elif email:
            # Use part of email as name if full name not available
            name_part = email.split('@')[0]
            return f"Hi {name_part} ({email})"
        else:
            # Fallback to generic greeting
            return "Hi there! Welcome back."


# Create a singleton instance of the UserService
user_service = UserService()