"""
NOTE: don't delete these entity imports,
they can appear as unused in your IDE, but they are used by SQLAlchemny to manage schema
"""

from adaptors.repository.base import Base
from adaptors.repository.entities.user import model as user
from adaptors.repository.entities.video_log import model as video_log
from adaptors.repository.engine import engine

if __name__ == "__main__":
    """
    Note that we do not try to migrate yet
    nor do we programmatically clear the tables
    we blow them all away right now by removing the volume
    """
    Base.metadata.create_all(bind=engine)
    print("Created all tables successfully")
