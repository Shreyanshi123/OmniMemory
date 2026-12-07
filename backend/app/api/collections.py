from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.database import get_db
from app.models.collection import Collection, CollectionMemory
from app.models.memory import Memory
from app.schemas.collection import CollectionCreate

router = APIRouter(prefix="/collections", tags=["Collections"])


def _owned_collection(db: Session, user_id: int, collection_id: int) -> Collection:
    collection = db.query(Collection).filter(
        Collection.id == collection_id,
        Collection.user_id == user_id,
    ).first()
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection not found")
    return collection


def _collection_payload(collection: Collection, memory_count: int) -> dict:
    return {
        "id": collection.id,
        "name": collection.name,
        "description": collection.description,
        "created_at": collection.created_at.isoformat() if collection.created_at else None,
        "memory_count": memory_count,
    }


@router.get("")
def list_collections(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Collection, func.count(CollectionMemory.id)).outerjoin(
        CollectionMemory, CollectionMemory.collection_id == Collection.id,
    ).filter(
        Collection.user_id == current_user["id"],
    ).group_by(Collection.id).order_by(Collection.name).all()
    return [_collection_payload(collection, count) for collection, count in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_collection(data: CollectionCreate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    exists = db.query(Collection.id).filter(
        Collection.user_id == current_user["id"],
        func.lower(Collection.name) == data.name.lower(),
    ).first()
    if exists:
        raise HTTPException(status_code=409, detail="A collection with this name already exists")

    collection = Collection(user_id=current_user["id"], name=data.name, description=data.description)
    db.add(collection)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="A collection with this name already exists") from error
    db.refresh(collection)
    return _collection_payload(collection, 0)


@router.get("/{collection_id}/memories")
def list_collection_memories(collection_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    _owned_collection(db, current_user["id"], collection_id)
    return db.query(Memory).join(
        CollectionMemory, CollectionMemory.memory_id == Memory.id,
    ).filter(
        CollectionMemory.collection_id == collection_id,
        Memory.user_id == current_user["id"],
    ).order_by(Memory.created_at.desc()).all()


@router.post("/{collection_id}/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def add_memory(collection_id: int, memory_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    _owned_collection(db, current_user["id"], collection_id)
    memory_exists = db.query(Memory.id).filter(
        Memory.id == memory_id,
        Memory.user_id == current_user["id"],
    ).first()
    if memory_exists is None:
        raise HTTPException(status_code=404, detail="Memory not found")

    link = db.query(CollectionMemory.id).filter(
        CollectionMemory.collection_id == collection_id,
        CollectionMemory.memory_id == memory_id,
    ).first()
    if link is None:
        db.add(CollectionMemory(collection_id=collection_id, memory_id=memory_id))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            # A parallel request may have added the same memory already.
            if not db.query(CollectionMemory.id).filter(
                CollectionMemory.collection_id == collection_id,
                CollectionMemory.memory_id == memory_id,
            ).first():
                raise


@router.delete("/{collection_id}/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_memory(collection_id: int, memory_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    _owned_collection(db, current_user["id"], collection_id)
    memory_exists = db.query(Memory.id).filter(
        Memory.id == memory_id,
        Memory.user_id == current_user["id"],
    ).first()
    if memory_exists is None:
        raise HTTPException(status_code=404, detail="Memory not found")
    db.query(CollectionMemory).filter(
        CollectionMemory.collection_id == collection_id,
        CollectionMemory.memory_id == memory_id,
    ).delete(synchronize_session=False)
    db.commit()


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_collection(collection_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    collection = _owned_collection(db, current_user["id"], collection_id)
    db.query(CollectionMemory).filter(
        CollectionMemory.collection_id == collection_id,
    ).delete(synchronize_session=False)
    db.delete(collection)
    db.commit()
