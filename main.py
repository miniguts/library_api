from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import uvicorn

from app import schemas, crud, auth, database, models
from app.database import engine
from app.routers import readers, books, auth_router


database.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(readers.router)
app.include_router(books.router)
app.include_router(auth_router.router)


@app.post("/borrow/")
def borrow_book(
    request: schemas.BorrowRequest,
    db: Session = Depends(database.get_db),
    user: models.User = Depends(auth.get_current_user)
):
    return crud.borrow_book(db, request.book_id, request.reader_id)


@app.post("/return/", tags=['Readers'])
def return_book(request: schemas.ReturnRequest,
                db: Session = Depends(auth.get_current_user)):
    return crud.return_book(db, request.book_id, request.reader_id)


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
