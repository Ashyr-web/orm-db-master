"""
Main module - demonstrates database operations
"""
import asyncio
import random
import time
from typing import List

# Import models and database utilities
from db import User, init_db, get_session


async def create_user(username: str, age: int) -> User:
    """
    Create a new user in database
    
    Args:
        username: User's username (must be unique)
        age: User's age
        
    Returns:
        Created User object or None if failed
    """
    session = get_session()
    try:
        # Check if user already exists
        existing_user = session.query(User).filter_by(username=username).first()
        if existing_user:
            print(f"⚠️  User '{username}' already exists (id={existing_user.id})")
            return existing_user
        
        # Create new user
        user = User(username=username, age=age)
        session.add(user)
        session.commit()
        print(f"✅ Created user: {user}")
        return user
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error creating user '{username}': {e}")
        return None
    finally:
        session.close()


async def get_all_users() -> List[User]:
    """
    Get all users from database
    
    Returns:
        List of User objects
    """
    session = get_session()
    try:
        users = session.query(User).all()
        return users
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
        return []
    finally:
        session.close()


async def get_user_by_id(user_id: int) -> User:
    """Get user by ID"""
    session = get_session()
    try:
        user = session.query(User).filter_by(id=user_id).first()
        return user
    except Exception as e:
        print(f"❌ Error fetching user {user_id}: {e}")
        return None
    finally:
        session.close()


async def update_user(user_id: int, age: int) -> bool:
    """Update user's age"""
    session = get_session()
    try:
        user = session.query(User).filter_by(id=user_id).first()
        if user:
            old_age = user.age
            user.age = age
            session.commit()
            print(f"✅ Updated user {user_id}: age {old_age} → {age}")
            return True
        else:
            print(f"❌ User {user_id} not found")
            return False
    except Exception as e:
        session.rollback()
        print(f"❌ Error updating user: {e}")
        return False
    finally:
        session.close()


async def delete_user(user_id: int) -> bool:
    """Delete user by ID"""
    session = get_session()
    try:
        user = session.query(User).filter_by(id=user_id).first()
        if user:
            username = user.username
            session.delete(user)
            session.commit()
            print(f"✅ Deleted user: {username} (id={user_id})")
            return True
        else:
            print(f"❌ User {user_id} not found")
            return False
    except Exception as e:
        session.rollback()
        print(f"❌ Error deleting user: {e}")
        return False
    finally:
        session.close()


async def main():
    """Main application flow"""
    print("\n" + "="*50)
    print("🗄️  ORM-DB Project - SQLAlchemy Demo")
    print("="*50 + "\n")
    
    # 1. Initialize database
    print("📦 Step 1: Initialize database...")
    init_db()
    print()
    
    # 2. Create users
    print("👥 Step 2: Creating users...")
    users_data = [
        ('johny', 28),
        ('jane', 34),
        ('jim', 45),
        ('jill', 22),
        ('alex', 30),
    ]
    
    for username, age in users_data:
        await create_user(username=username, age=age)
        await asyncio.sleep(0.1)  # Small delay
    print()
    
    # 3. Get all users
    print("📋 Step 3: Fetching all users...")
    users = await get_all_users()
    print(f"Total users: {len(users)}")
    for user in users:
        print(f"  • {user}")
    print()
    
    # 4. Get specific user
    print("🔍 Step 4: Getting user by ID...")
    user = await get_user_by_id(1)
    if user:
        print(f"User found: {user}")
    print()
    
    # 5. Update user
    print("✏️  Step 5: Updating user age...")
    await update_user(1, 99)
    print()
    
    # 6. Show updated data
    print("📋 Step 6: Fetching all users again...")
    users = await get_all_users()
    for user in users:
        print(f"  • {user}")
    print()
    
    # 7. Delete user
    print("🗑️  Step 7: Deleting user...")
    await delete_user(5)
    print()
    
    # 8. Final state
    print("📋 Step 8: Final state...")
    users = await get_all_users()
    print(f"Total users: {len(users)}")
    for user in users:
        print(f"  • {user}")
    print()


if __name__ == "__main__":
    start_time = time.time()
    asyncio.run(main())
    end_time = time.time()
    
    print("="*50)
    print(f"⏱️  Total time: {end_time - start_time:.2f} seconds")
    print("="*50)
