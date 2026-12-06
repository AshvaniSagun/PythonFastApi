
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware 
from routes import tasks #importing the tasks.py file from routes folder.
#Middleware is code that executes between an incoming HTTP request and your API endpoint, and can also process the outgoing response.

app = FastAPI(title="Task Management API") #This creates your application instance.

# Allow React frontend
origins = [
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router( #Take all routes defined inside tasks.py and Register them under /tasks.
    tasks.router,
    prefix="/tasks"
)

@app.get("/home",tags=["Default Main File"])  # Decorator
def homeAPI():
    return {
        "name": "Ashvani",
        "Age": 12,
        "Address": "Ecity",
        "Phone": 8123057468
    }
