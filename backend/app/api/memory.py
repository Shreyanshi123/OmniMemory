from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

print("MEMORY STEP 1: FastAPI imports complete", flush=True)

from app.database.database import get_db
from app.core.config import settings

print("MEMORY STEP 2: Database dependency imported", flush=True)

from app.schemas.memory import (
    MemoryCreate,
    MemoryResponse,
    MemoryUpdate,
)

print("MEMORY STEP 3: Memory schemas imported", flush=True)

from app.services.memory_service import MemoryService

print("MEMORY STEP 4: Memory service imported", flush=True)

from app.auth.dependencies import get_current_user

print("MEMORY STEP 5: Auth dependency imported", flush=True)

from app.services.vision_service import VisionService

print("MEMORY STEP 6: Vision service imported", flush=True)

from app.models.memory import Memory

print("MEMORY STEP 7: Memory model imported", flush=True)

from app.pipeline.memory_pipeline import MemoryPipeline

print("MEMORY STEP 8: Memory pipeline imported", flush=True)

from app.services.memory_relation_service import (
    MemoryRelationService,
)

print("MEMORY STEP 9: Memory relation service imported", flush=True)

from app.services.memory_graph_service import MemoryGraphService

print("MEMORY STEP 10: Memory graph service imported", flush=True)


router = APIRouter(
    prefix="/memory",
    tags=["Memory"],
)
MAX_UPLOAD_BYTES = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024


def _validate_upload_size(payload: bytes) -> None:
    if not payload:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")
    if len(payload) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB} MB upload limit")


def _is_supported_image(payload: bytes) -> bool:
    return (
        payload.startswith(b"\x89PNG\r\n\x1a\n")
        or payload.startswith(b"\xff\xd8\xff")
        or payload.startswith((b"GIF87a", b"GIF89a"))
        or (payload.startswith(b"RIFF") and payload[8:12] == b"WEBP")
        or payload.startswith(b"BM")
    )


@router.post(
    "/create",
    response_model=MemoryResponse,
)
def create_memory(
    memory: MemoryCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryService.create_memory(
        db=db,
        user_id=current_user["id"],
        memory_data=memory,
    )


@router.post(
    "/upload-pdf",
    response_model=MemoryResponse,
)
def upload_pdf(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    payload = file.file.read(MAX_UPLOAD_BYTES + 1)
    _validate_upload_size(payload)
    if not payload.startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="Upload a valid PDF document")
    file.file.seek(0)
    return MemoryService.create_pdf_memory(
        db=db,
        user_id=current_user["id"],
        file=file,
    )


@router.post("/upload-image")
def upload_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    image_bytes = file.file.read(MAX_UPLOAD_BYTES + 1)
    _validate_upload_size(image_bytes)
    if not _is_supported_image(image_bytes):
        raise HTTPException(status_code=415, detail="Upload a valid PNG, JPEG, GIF, BMP or WebP image")

    extracted_text = VisionService.extract_text(
        image_bytes
    )

    memory = Memory(
        user_id=current_user["id"],
        title=file.filename,
        raw_text=extracted_text,
        source_type="IMAGE",
        status="PROCESSING",
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    metadata = MemoryPipeline.process(memory)

    memory.title = metadata["title"]
    memory.summary = metadata["summary"]
    memory.memory_type = metadata["memory_type"]
    memory.keywords = metadata["keywords"]
    memory.topics = metadata["topics"]
    memory.people = metadata["people"]
    memory.organizations = metadata["organizations"]
    memory.locations = metadata["locations"]
    memory.dates = metadata["dates"]
    memory.products = metadata["products"]
    memory.entities = metadata["entities"]
    memory.language = metadata["language"]
    memory.sentiment = metadata["sentiment"]
    memory.chunk_count = metadata["chunk_count"]
    memory.status = "READY"

    db.commit()
    db.refresh(memory)

    return {
        "message": "Image uploaded successfully",
        "memory_id": memory.id,
    }


@router.get("/stats")
def get_dashboard_stats(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryService.get_dashboard_stats(
        db=db,
        user_id=current_user["id"],
    )


@router.get("/search")
def search_memories(
    q: str = Query(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryService.search_memories(
        db=db,
        user_id=current_user["id"],
        query=q,
    )


@router.get("/export")
def export_memories(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    memories = MemoryService.get_user_memories(
        db=db,
        user_id=current_user["id"],
    )
    fields = (
        "id", "title", "raw_text", "summary", "memory_type", "keywords",
        "topics", "people", "organizations", "locations", "dates",
        "products", "entities", "language", "sentiment", "source_type",
        "status", "created_at", "updated_at",
    )
    archive = []
    for memory in memories:
        item = {}
        for field in fields:
            value = getattr(memory, field)
            item[field] = value.isoformat() if hasattr(value, "isoformat") else value
        archive.append(item)
    return JSONResponse(
        content={"format": "omnimemory-export-v1", "memories": archive},
        headers={"Content-Disposition": 'attachment; filename="omnimemory-backup.json"'},
    )

@router.get(
    "/list",
    response_model=list[MemoryResponse],
)
def get_memories(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryService.get_user_memories(
        db=db,
        user_id=current_user["id"],
    )


@router.delete("/delete/{memory_id}")
def delete_memory(
    memory_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryService.delete_memory(
        db=db,
        user_id=current_user["id"],
        memory_id=memory_id,
    )


@router.get("/graph")
def get_memory_graph(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryGraphService.get_graph(
        db=db,
        user_id=current_user["id"],
    )


@router.get(
    "/{memory_id}",
    response_model=MemoryResponse,
)
def get_memory(
    memory_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryService.get_memory(
        db=db,
        user_id=current_user["id"],
        memory_id=memory_id,
    )


@router.put(
    "/{memory_id}",
    response_model=MemoryResponse,
)
def update_memory(
    memory_id: int,
    memory: MemoryUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MemoryService.update_memory(
        db=db,
        memory_id=memory_id,
        user_id=current_user["id"],
        memory_data=memory,
    )


@router.get("/{memory_id}/related")
def get_related_memories(
    memory_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return MemoryRelationService.get_related_memories(
        db=db,
        user_id=current_user["id"],
        memory_id=memory_id,
    )


print("MEMORY STEP 11: Memory router ready", flush=True)








