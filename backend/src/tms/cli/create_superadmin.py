
from getpass import getpass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from tms.core.security import hash_password
from tms.database.database_connection import SessionLocal
from tms.models.user import User


def create_superadmin():
    db = SessionLocal()

    try:
        # Only allow this bootstrap command before the first Superadmin exists.
        existing_superadmin = db.scalar(
            select(User).where(User.role == "superadmin")
        )

        if existing_superadmin:
            print("A Superadmin already exists.")
            print("Use the application to create additional Superadmins.")
            return

        print("\n=== Create First Superadmin ===\n")

        name = input("Full name: ").strip()
        email = input("Email: ").strip().lower()
        employee_id = input("Employee ID: ").strip()

        if not name or not email or not employee_id:
            print("All fields are required.")
            return

        existing_email = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_email:
            print("This email is already registered.")
            return

        existing_employee = db.scalar(
            select(User).where(User.employee_id == employee_id)
        )

        if existing_employee:
            print("This employee ID is already registered.")
            return

        password = getpass("Password: ")
        confirm_password = getpass("Confirm password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 12:
            print("Password must be at least 12 characters long.")
            return

        superadmin = User(
            name=name,
            email=email,
            employee_id=employee_id,
            password_hash=hash_password(password),
            role="superadmin",
            registration_status="approved",
            is_active=True,
            is_email_verified=True,
        )

        db.add(superadmin)
        db.commit()

        print("\nSuperadmin created successfully!")
        print(f"Name: {superadmin.name}")
        print(f"Email: {superadmin.email}")
        print(f"Employee ID: {superadmin.employee_id}")

    except IntegrityError:
        db.rollback()
        print("Could not create Superadmin. Email or employee ID may already exist.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_superadmin()
