from fastapi import APIRouter
from pydantic import BaseModel
from services.ia import responder_con_gemini

router = APIRouter(prefix="/chat", tags=["Chat"])


class Pregunta(BaseModel):
    pregunta: str
    session_id: str = "director"
    director_id: int | None = None

@router.post("/")
def chat(datos: Pregunta):
    respuesta = responder_con_gemini(
        datos.pregunta,
        datos.session_id,
        datos.director_id
    )

    return {"respuesta": respuesta}