from pydantic import BaseModel


class MuscleGroupBase(BaseModel):
    name: str
    description: str | None = None


class MuscleGroupCreate(MuscleGroupBase):
    pass


class MuscleGroupUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class MuscleGroupOut(MuscleGroupBase):
    id: int

    model_config = {"from_attributes": True}