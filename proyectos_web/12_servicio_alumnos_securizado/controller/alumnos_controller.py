from typing import List
from fastapi import HTTPException, APIRouter, Response, Depends
from model.alumnos_model import Alumno
from security.user_model import User
from service.alumnos_service import AlumnosService
from security.security_config import require_admin, get_user

router = APIRouter()
servicio = AlumnosService()

@router.post("/alumno", response_model=Alumno)
def alta_alumno(alumno: Alumno, user=Depends(require_admin)):
    alumno = servicio.alta_alumno(alumno)
    if alumno is None:
        raise HTTPException(status_code = 409, detail = "No admite email y curso repetido")
    return alumno

@router.get("/alumnos", response_model=List[Alumno])
def buscar_alumnos(user=Depends(get_user)):
    return servicio.buscar_alumnos()

@router.get("/alumnos/{curso}", response_model=List[Alumno])
def buscar_alumnos_curso(curso: str):
    return servicio.buscar_alumnos_curso(curso)

# @router.get("/alumno/{curso}&{email}")
# def buscar_alumno_curso_email(curso, email):
#     return servicio.buscar_alumno_curso_email(curso, email)

@router.delete("/alumno/{email}", response_model=Alumno | None)
def eliminar_libro(email: str, user=Depends(require_admin)):
    return servicio.eliminar_alumno(email)

