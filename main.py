from fastapi import FastAPI
from routers.chat import router as chat_router

app = FastAPI(title="Asistente Virtual IISEM")

app.include_router(chat_router)

@app.get("/")
def inicio():
    return {"mensaje": "Asistente virtual funcionando"}