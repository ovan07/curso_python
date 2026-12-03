from typing import List, Union
from fastapi import HTTPException, APIRouter
from model.producto_model import Producto, ProductoFisico, ProductoDigital
from service.productos_service import ProductosService

router = APIRouter()
servicio = ProductosService()


@router.post("/producto_fisico", response_model=ProductoFisico)
def alta_producto_fisico(producto_fisico: ProductoFisico):
    return alta_producto(producto_fisico)

@router.post("/producto_digital", response_model=ProductoDigital)
def alta_producto_digital(producto_digital: ProductoDigital):
    return alta_producto(producto_digital)

def alta_producto(producto: ProductoFisico | ProductoDigital):
    producto = servicio.alta_producto(producto)
    if producto is None:
        raise HTTPException(status_code=409, detail="No se admite un producto ya registrado")
    return producto

@router.get("/productos", response_model=list[Union[ProductoFisico, ProductoDigital]])
def buscar_productos():
    return servicio.buscar_productos()

@router.get("/productos_fisicos", response_model=List[ProductoFisico])
def buscar_productos():
    return servicio.buscar_productos_fisicos()

@router.get("/productos_digitales", response_model=List[ProductoDigital])
def buscar_productos():
    return servicio.buscar_productos_digitales()
