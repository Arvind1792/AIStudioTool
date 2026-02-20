from enum import Enum
from pydantic import BaseModel, Field, conint

class Gender(str, Enum):
    male = "male"
    female = "female"
    other = "other"
    prefer_not_to_say = "prefer_not_to_say"

class UserProfileIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: conint(ge=0, le=120)  # type: ignore
    gender: Gender

class UserProfileOut(BaseModel):
    userId: str
    name: str
    age: int
    gender: Gender
    createdAt: str
    updatedAt: str
