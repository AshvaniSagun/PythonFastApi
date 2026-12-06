from fastapi import APIRouter, FastAPI, HTTPException, status
#APIRouter helps us organize API endpoints into separate modules.
from fastapi.responses import Response
from pydantic import BaseModel, Field, model_validator #Pydantic's BaseModel provides similar type definitions, along with data validation and serialization.

router = APIRouter() #creates a router instance.

# ---------------------------------
# 1. PYDANTIC MODELS
# ---------------------------------

# Used for POST API
class TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str | None = None
    completed: bool = False


# Used for PUT API
class TaskUpdate(BaseModel):
    title: str = Field(min_length=1)
    description: str | None
    completed: bool


# Used for PATCH API
class TaskPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    completed: bool | None = None

# If title is provided, it cannot be null or empty
@model_validator(mode="after")
def validate_title(self):
    if self.title is not None and not self.title.strip():
      raise ValueError("Title cannot be empty")
    return self

# Used for API response and database representation
class Task(BaseModel): #This means we're creating a Python class called Task that inherits functionality from Pydantic's BaseModel.
    id: int
    title: str = Field(min_length=1) #Field() allows you to define additional validation rules and metadata.
    description: str | None
    completed: bool

#TEMPORARY IN-MEMORY DATABASE
tasks: dict[int, Task] = { 
    1: Task(
        id=1,
        title="Learn FastAPI",
        description="Prepare for backend interview",
        completed=False
    ),
    2: Task(
        id=2,
        title="Learn Python",
        description="Practice Python basics",
        completed=True
    )
}

next_id = 3
#GET ALL TASKS
@router.get("",response_model=list[Task],tags=["Task Management APIs"]) #registers a GET endpoint on that router.
def get_tasks():
    return list(tasks.values())

#GET TASK BY ID
@router.get("/{task_id}",response_model=Task,tags=["Task Management APIs"])
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]

#CREATE TASK - POST
#global is a keyword used inside a function to declare that a variable refers to a module-level (global) variable, 
#rather than creating a new local variable inside that function.
@router.post("",response_model=Task,status_code=status.HTTP_201_CREATED,tags=["Task Management APIs"])
def create_task(task: TaskCreate):
    global next_id
    new_task = Task(id=next_id, **task.dict())
    tasks[next_id] = new_task
    next_id += 1
    return new_task

#REPLACE TASK - PUT
@router.put("/{task_id}",response_model=Task,tags=["Task Management APIs"])
def update_task(task_id: int, task: TaskUpdate):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    updated_task = Task(id=task_id, **task.dict())
    tasks[task_id] = updated_task
    return updated_task

#PARTIALLY UPDATE TASK - PATCH
@router.patch("/{task_id}",response_model=Task,tags=["Task Management APIs"]) 
def patch_task(task_id: int, task: TaskPatch):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    existing_task = tasks[task_id]
    updated_data = task.dict(exclude_unset=True)
    updated_task = existing_task.copy(update=updated_data)
    tasks[task_id] = updated_task
    return updated_task

#DELETE TASK
@router.delete("/{task_id}",status_code=status.HTTP_204_NO_CONTENT,tags=["Task Management APIs"])
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)