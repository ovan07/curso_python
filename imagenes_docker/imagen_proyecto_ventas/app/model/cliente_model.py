from datetime import date
from typing import Optional
from pydantic import BaseModel


class Cliente(BaseModel):
    id: Optional[int] = None
    nombre: str
    email: str
    ciudad: str
    fecha_alta: date