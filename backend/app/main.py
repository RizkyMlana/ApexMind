from fastapi import FastAPI

app = FastAPI(
    title="ApexMind API",
    description="Open source AI Race Engineer for F1 22",
    version= "0.1.0",
)

@app.get("/")
async def root():
    return {
        "name": "ApexMind",
        "status" : "running",
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}