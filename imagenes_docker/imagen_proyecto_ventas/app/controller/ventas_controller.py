from datetime import date
from typing import List, Optional
from fastapi import HTTPException, APIRouter
from model.ventas_model import Venta
from service.ventas_service import VentasService, RecursoNoEncontrado, StockInsuficiente

router = APIRouter()
servicio = VentasService()


@router.post("/venta", response_model=Venta, status_code=201)
def guardar_venta(venta: Venta):
    try:
        return servicio.alta_venta(venta)
    except RecursoNoEncontrado as error:
        raise HTTPException(status_code=404, detail=str(error))
    except StockInsuficiente as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.get("/ventas", response_model=List[Venta])
def buscar_ventas(desde: Optional[date] = None, hasta: Optional[date] = None):
    return servicio.buscar_ventas(desde, hasta)


@router.get("/venta/{id}", response_model=Venta)
def buscar_venta(id: int):
    venta = servicio.buscar_venta(id)
    if venta is None:
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    return venta
