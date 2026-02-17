from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, Base, SessionLocal
import models, schemas, auth, ai_engine
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError

Base.metadata.create_all(bind=engine)

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        user_id = payload.get("sub")
        return db.query(models.User).filter(models.User.id == user_id).first()
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.post("/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    hashed = auth.hash_password(user.password)
    db_user = models.User(email=user.email, password=hashed)
    db.add(db_user)
    db.commit()
    return {"message": "User created"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = auth.create_token({"sub": user.id})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/study")
def add_study(data: schemas.StudyCreate,
              db: Session = Depends(get_db),
              current_user: models.User = Depends(get_current_user)):
    study = models.StudySession(
        user_id=current_user.id,
        subject=data.subject,
        duration=data.duration,
        productivity=data.productivity,
        mood=data.mood
    )
    db.add(study)
    db.commit()
    return {"message": "Study session added"}

@app.get("/study")
def get_studies(db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    return db.query(models.StudySession).filter(
        models.StudySession.user_id == current_user.id
    ).all()

@app.get("/ai-insights")
def insights(db: Session = Depends(get_db),
             current_user: models.User = Depends(get_current_user)):
    sessions = db.query(models.StudySession).filter(
        models.StudySession.user_id == current_user.id
    ).all()
    return ai_engine.analyze_sessions(sessions)
