from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import SessionLocal, get_db
from app.database.tables import ResearchRun, User
from app.models.schemas import RegisterRequest, ResearchCreate, ResearchResponse, TokenResponse
from app.services.research_runner import run_research

router = APIRouter(prefix="/api")


@router.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/auth/token", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form.username))
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return TokenResponse(access_token=create_access_token(user.id))


def execute_research(run_id: str) -> None:
    db = SessionLocal()
    try:
        run_research(db, run_id)
    finally:
        db.close()


@router.post("/research", response_model=ResearchResponse, status_code=status.HTTP_202_ACCEPTED)
def create_research(payload: ResearchCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = ResearchRun(user_id=user.id, topic=payload.topic)
    db.add(run)
    db.commit()
    db.refresh(run)
    background_tasks.add_task(execute_research, run.id)
    return run


@router.get("/research", response_model=list[ResearchResponse])
def list_research(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return list(db.scalars(select(ResearchRun).where(ResearchRun.user_id == user.id).order_by(ResearchRun.created_at.desc())))


@router.get("/research/{run_id}", response_model=ResearchResponse)
def get_research(run_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = db.scalar(select(ResearchRun).where(ResearchRun.id == run_id, ResearchRun.user_id == user.id))
    if not run:
        raise HTTPException(status_code=404, detail="Research run not found")
    return run

