import os

from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


engine = create_engine(
    os.environ.get("TASK_DATABASE_URL", "sqlite:///./tasks.db"),
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True)
    status = Column(String, nullable=False)
    number_of_people = Column(Integer)
    error = Column(String)


Base.metadata.create_all(bind=engine)


def create_task(task_id):
    with SessionLocal() as session:
        session.add(Task(id=task_id, status="uploaded"))
        session.commit()


def update_task_status(
    task_id,
    status,
    number_of_people=None,
    error=None,
):
    with SessionLocal() as session:
        task = session.query(Task).filter(Task.id == task_id).first()
        if task is None:
            raise ValueError(f"Task not found: {task_id}")

        task.status = status
        task.number_of_people = number_of_people
        task.error = error
        session.commit()
        return True


def get_task(task_id):
    with SessionLocal() as session:
        task = session.query(Task).filter(Task.id == task_id).first()
        if task is None:
            return None

        return {
            "id": task.id,
            "status": task.status,
            "number_of_people": task.number_of_people,
            "error": task.error,
        }
