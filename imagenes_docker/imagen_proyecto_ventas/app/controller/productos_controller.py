from typing import List, Union
from fastapi import HTTPException, APIRouter
from model.producto_model import Producto, ProductoFisico, ProductoDigital
from service.productos_service import ProductosService

router = APIRouter()
servicio = ProductosService()


@router.post("/producto", response_model=Producto)
def alta_producto(producto: ProductoFisico | ProductoDigital):
    cliente = servicio.alta_producto(producto)
    if cliente is None:
        raise HTTPException(status_code = 409, detail = "No se admite un producto ya registrado")
    return cliente

@router.get("/productos", response_model=list[Union[ProductoFisico, ProductoDigital]])
def buscar_productos():
    return servicio.buscar_productos()

@router.get("/productos_fisicos", response_model=List[ProductoFisico])
def buscar_productos():
    return servicio.buscar_productos_fisicos()

@router.get("/productos_digitales", response_model=List[ProductoDigital])
def buscar_productos():
    return servicio.buscar_productos_digitales()
