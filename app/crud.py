from app import models, schemas

from fastapi import HTTPException
from passlib.context import CryptContext
from sqlalchemy import and_
from sqlalchemy.orm import Session

from datetime import datetime, timezone


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = pwd_context.hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def create_book(db: Session, book: schemas.BookCreate):
    db_book = models.Book(**book.dict())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def get_books(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Book).offset(skip).limit(limit).all()


def create_reader(db: Session, reader: schemas.ReaderCreate):
    db_reader = models.Reader(**reader.dict())
    db.add(db_reader)
    db.commit()
    db.refresh(db_reader)
    return db_reader


def get_books_borrowed_by_reader(db: Session, reader_id: int):
    records = (
        db.query(models.BorrowedBook)
        .filter(
            and_(
                models.BorrowedBook.reader_id == reader_id,
                models.BorrowedBook.return_date.is_(None),
            )
        )
        .all()
    )
    return [r.book for r in records]


def borrow_book(db: Session, book_id: int, reader_id: int):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    if book.copies < 1:  # type: ignore
        raise HTTPException(status_code=400, detail="Book unavailable")

    count = (
        db.query(models.BorrowedBook)
        .filter(
            and_(
                models.BorrowedBook.reader_id == reader_id,
                models.BorrowedBook.return_date.is_(None),
            )
        )
        .count()
    )
    if count >= 3:
        raise HTTPException(
            status_code=400,
            detail="Reader already has 3 books"
        )

    book.copies -= 1  # type: ignore
    borrow = models.BorrowedBook(book_id=book_id, reader_id=reader_id)
    db.add(borrow)
    db.commit()

    return {"message": "Book borrowed successfully"}


def return_book(db: Session, book_id: int, reader_id: int):
    borrowing = (
        db.query(models.BorrowedBook)
        .filter(
            models.BorrowedBook.book_id == book_id,
            models.BorrowedBook.reader_id == reader_id,
            models.BorrowedBook.return_date.is_(None),
        )
        .first()
    )

    if not borrowing:
        raise HTTPException(
            status_code=404,
            detail="Borrowing record not found"
        )

    borrowing.return_date = datetime.now(timezone.utc)

    book = db.get(models.Book, book_id)
    if book:
        book.copies += 1

    db.commit()
    return {"message": "Book returned successfully"}
