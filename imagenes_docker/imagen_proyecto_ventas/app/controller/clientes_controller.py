from typing import List
from fastapi import HTTPException, APIRouter
from model.cliente_model import Cliente
from service.clientes_service import ClientesService

router = APIRouter()
servicio = ClientesService()


@router.post("/cliente", response_model=Cliente)
def alta_cliente(cliente: Cliente):
    cliente = servicio.alta_cliente(cliente)
    if cliente is None:
        raise HTTPException(status_code = 409, detail = "No se admite un cliente con el mismo 'email' registrado")
    return cliente

@router.get("/clientes", response_model=List[Cliente])
def buscar_clientes():
    return servicio.buscar_clientes()


