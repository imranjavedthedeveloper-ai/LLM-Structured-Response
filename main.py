from fastapi import FastAPI
from routes import query_router
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Token_Usage"],
)

app.include_router(query_router)

@app.get("/")
async def home():
    return {
        "message": "Welcome to the Application. Access the documentation at /docs or /redoc."
    }

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app=app, port=5000)
