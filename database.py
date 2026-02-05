import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from langgraph.checkpoint.sqlite import SqliteSaver
import os

# Database configuration
DB_NAME = "cold_email_system.db"
DB_PATH = os.path.join("data", DB_NAME)
DATABASE_URL = f"sqlite:///{DB_PATH}"

Base = declarative_base()

class AuditLog(Base):
    __tablename__ = 'audit_log'

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    lead_email = Column(String)
    lead_name = Column(String)
    research_context = Column(Text)  # Storing as JSON string or plain text
    email_body = Column(Text)
    status = Column(String)

def init_db():
    """Initialize the database and create tables."""
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(engine)
    return engine

def get_session():
    """Get a SQLAlchemy session."""
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    return Session()

def get_checkpointer():
    """Get a SqliteSaver checkpointer for LangGraph."""
    # Ensure the database file exists or is handled by sqlite3 connection
    # isolation_level=None enables autocommit mode
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)
    return SqliteSaver(conn)

def log_email(lead_email, lead_name, research_context, email_body, status="SENT"):
    """Log an email event to the audit log."""
    session = get_session()
    try:
        log_entry = AuditLog(
            lead_email=lead_email,
            lead_name=lead_name,
            research_context=str(research_context),
            email_body=email_body,
            status=status
        )
        session.add(log_entry)
        session.commit()
    except Exception as e:
        print(f"Error logging email: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")
