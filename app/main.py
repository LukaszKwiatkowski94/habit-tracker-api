from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth

app = FastAPI(
    title="Habit Tracker API",
    description="API for a Habit Tracker application to help users build and maintain good habits.",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    """Create database tables on startup"""
    from app.models import User, Habit, CheckIn  # Import models to register them
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created!")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Habit Tracker API is running! 🚀",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check():
    """Check if the API is healthy"""
    return {"status": "healthy", "version": "1.0.0"}

# Tu będziemy dodawać routery
app.include_router(auth.router)
# app.include_router(habits.router)