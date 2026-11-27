from contextlib import asynccontextmanager
from uuid import uuid4
from fastapi import FastAPI, status, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped, mapped_column, Session

DATABASE_URL = "postgresql+psycopg://postgres:admin@localhost:15432/postgres"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind = engine)

class Base(DeclarativeBase):
    id: Mapped[str] = mapped_column(primary_key=True, default= lambda: str(uuid4()))

class TaskORM(Base):
    __tablename__ = "tasks"

    title: Mapped[str]
    completed: Mapped[bool] = mapped_column(default=False)

class CategoryORM(Base):
    __tablename__ = "category"

    name: Mapped[str]

@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins = "http://localhost:3000",
    allow_methods = "*"
)

class TaskSchema(BaseModel):
    id: str
    title: str
    completed: bool
class TaskCreationSchema(BaseModel):
    title: str
class TaskUpdateSchema(BaseModel):
    title: str | None = None
    completed: bool | None = None

class CategorySchema(BaseModel):
    id: str
    name: str
class CategoryCreationSchema(BaseModel):
    name: str

class CategoryUpdateSchema(BaseModel):
    name: str | None = None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def task_orm_to_model(taskorm: TaskORM) -> TaskSchema:
    return TaskSchema(id = taskorm.id, title= taskorm.title, completed=taskorm.completed)

def category_orm_to_model(categoryorm: CategoryORM) -> CategorySchema:
    return CategorySchema(id = categoryorm.id, name = categoryorm.name)


@app.get("/tasks")
def read_tasks(db: Session = Depends(get_db)) -> list[TaskSchema]:
    task_from_db = db.scalars(select(TaskORM)).all()
    return [task_orm_to_model(task) for task in task_from_db]

@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreationSchema, db:  Session = Depends(get_db)) -> TaskSchema:
    new_task = TaskORM(title = payload.title, completed = False)
    db.add(new_task)
    db.commit()

    return task_orm_to_model(new_task)

@app.patch("/tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdateSchema, db:  Session = Depends(get_db)) -> TaskSchema:
    task_for_update = db.get(TaskORM, task_id)
    if payload.title:
        task_for_update.title = payload.title
    if payload.completed:
        task_for_update.completed = payload.completed
    db.commit()
    return task_orm_to_model(task_for_update)

@app.delete("/tasks/{task_id}", status_code = status.HTTP_204_NO_CONTENT)
def delete_task(task_id, db:  Session = Depends(get_db)) -> None:
    task_for_delete = db.get(TaskORM, task_id)
    db.delete(task_for_delete)
    db.commit()

@app.get("/categories", status_code=status.HTTP_200_OK)
def read_categories(db: Session = Depends(get_db)) -> list[CategorySchema]:
    category_from_db = db.scalars(select(CategoryORM)).all()
    return [category_orm_to_model(category) for category in category_from_db]

@app.post("/categories", status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreationSchema, db: Session = Depends(get_db)) -> CategorySchema:
    new_category = CategoryORM(name = payload.name)
    db.add(new_category)
    db.commit()
    return category_orm_to_model(new_category)

@app.patch("/categories/{category_id}", status_code=status.HTTP_200_OK)
def update_category(category_id: str, payload: CategoryUpdateSchema, db: Session = Depends(get_db)) -> CategorySchema:
    category_to_update = db.get(CategoryORM, category_id)
    if payload.name:
        category_to_update.name = payload.name
    db.commit()
    return category_orm_to_model(category_to_update)

@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: str, db: Session = Depends(get_db)) -> None:
    category_to_delete = db.get(CategoryORM, category_id)
    db.delete(category_to_delete)
    db.commit()