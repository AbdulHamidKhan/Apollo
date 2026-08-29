from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
import models
from routes import auth_routes, transfer_routes, request_routes, history_routes

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Money Movement API")

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for hackathon local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_routes.router, prefix="/api/auth", tags=["auth"])
app.include_router(transfer_routes.router, prefix="/api", tags=["transfer"])
app.include_router(request_routes.router, prefix="/api", tags=["requests"])
app.include_router(history_routes.router, prefix="/api", tags=["history"])

@app.get("/")
def read_root():
    return {"message": "Money Movement API is running."}
