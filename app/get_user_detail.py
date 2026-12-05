from clerk_backend_api import Clerk

if __package__:
    from .config import settings
else:
    from config import settings

if not settings.CLERK_SECRET_KEY:
    raise RuntimeError(
        "CLERK_SECRET_KEY is not set. Add it to the project-root .env file."
    )

clerk = Clerk(
    bearer_auth=settings.CLERK_SECRET_KEY
)

def get_clerk_user(clerk_id: str):
    user = clerk.users.get(user_id=clerk_id)
    return {
        "clerk_id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email_addresses[0].email_address
    }

print(get_clerk_user("user_3KxUMzkUduHcsrPCzKSUDzVHCPq"))