from pydantic import BaseModel
from datetime import datetime

class UserCreate(BaseModel):
    email: str
    password: str

class StudyCreate(BaseModel):
    subject: str
    duration: int
    productivity: int
    mood: str

class StudyOut(BaseModel):
    subject: str
    duration: int
    productivity: int
    mood: str
    start_time: datetime

    class Config:
        orm_mode = True
