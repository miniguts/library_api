from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas, database, auth

router = APIRouter(prefix="/readers", tags=["Readers"])


@router.post("/", response_model=schemas.ReaderResponse)
def create_reader(
    reader: schemas.ReaderCreate,
    db: Session = Depends(database.get_db),
    user: models.User = Depends(auth.get_current_user),
):
    if db.query(models.Reader).filter(
        models.Reader.email == reader.email
    ).first():
        raise HTTPException(status_code=400, detail="Reader already exists")
    new_reader = models.Reader(**reader.model_dump())
    db.add(new_reader)
    db.commit()
    db.refresh(new_reader)
    return new_reader


@router.get("/", response_model=List[schemas.ReaderResponse])
def list_readers(
    db: Session = Depends(database.get_db),
    user: models.User = Depends(auth.get_current_user),
):
    return db.query(models.Reader).all()


@router.get("/{reader_id}", response_model=schemas.ReaderResponse)
def get_reader(
    reader_id: int,
    db: Session = Depends(database.get_db),
    user: models.User = Depends(auth.get_current_user),
):
    reader = db.query(models.Reader).filter(
        models.Reader.id == reader_id
    ).first()
    if not reader:
        raise HTTPException(status_code=404, detail="Reader not found")
    return reader


@router.put("/{reader_id}", response_model=schemas.ReaderResponse)
def update_reader(
    reader_id: int,
    update: schemas.ReaderCreate,
    db: Session = Depends(database.get_db),
    user: models.User = Depends(auth.get_current_user),
):
    reader = db.query(models.Reader).filter(
        models.Reader.id == reader_id
    ).first()
    if not reader:
        raise HTTPException(status_code=404, detail="Reader not found")
    for key, value in update.dict().items():
        setattr(reader, key, value)
    db.commit()
    db.refresh(reader)
    return reader


@router.delete("/{reader_id}")
def delete_reader(
    reader_id: int,
    db: Session = Depends(database.get_db),
    user: models.User = Depends(auth.get_current_user),
):
    reader = db.query(models.Reader).filter(
        models.Reader.id == reader_id
    ).first()
    if not reader:
        raise HTTPException(status_code=404, detail="Reader not found")
    db.delete(reader)
    db.commit()
    return {"message": "Reader deleted"}
