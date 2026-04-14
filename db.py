"""
Database configuration and models for ORM-DB project
"""
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Create base class for models
Base = declarative_base()

# Database URL
DATABASE_URL = "sqlite:///example.db"

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Set to False in production
    connect_args={"check_same_thread": False}  # For SQLite only
)

# Create session factory
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class User(Base):
    """User model"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    age = Column(Integer)

    def __repr__(self):
        return f"User(id={self.id}, username='{self.username}', age={self.age})"


def init_db():
    """Initialize database - create all tables"""
    Base.metadata.create_all(engine)
    print("✅ Database initialized successfully!")


def get_session():
    """Get new database session"""
    return SessionLocal()
