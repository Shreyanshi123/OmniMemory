from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.database.database import Base


class Collection(Base):
    __tablename__ = "collections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(80), nullable=False)
    __table_args__ = (Index("uq_collection_user_name_ci", user_id, func.lower(name), unique=True),)

    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    memory_links = relationship("CollectionMemory", cascade="all, delete-orphan", back_populates="collection")


class CollectionMemory(Base):
    __tablename__ = "collection_memories"
    __table_args__ = (UniqueConstraint("collection_id", "memory_id", name="uq_collection_memory"),)

    id = Column(Integer, primary_key=True)
    collection_id = Column(Integer, ForeignKey("collections.id", ondelete="CASCADE"), nullable=False, index=True)
    memory_id = Column(Integer, ForeignKey("memories.id", ondelete="CASCADE"), nullable=False, index=True)
    added_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    collection = relationship("Collection", back_populates="memory_links")
