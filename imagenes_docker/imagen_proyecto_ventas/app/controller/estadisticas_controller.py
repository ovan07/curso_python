from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Query
from model.estadisticas_model import Resumen, VentasMes, ProductoTop, CategoriaStats, ClienteTop
from service.estadisticas_service import EstadisticasService

router = APIRouter(prefix="/estadisticas")
servicio = EstadisticasService()


@router.get("/resumen", response_model=Resumen)
def resumen(desde: Optional[date] = None, hasta: Optional[date] = None,
            categoria: Optional[str] = None):
    return servicio.resumen(desde, hasta, categoria)


@router.get("/ventas-mes", response_model=List[VentasMes])
def ventas_mes(desde: Optional[date] = None, hasta: Optional[date] = None,
               categoria: Optional[str] = None):
    return servicio.ventas_mes(desde, hasta, categoria)


@router.get("/top-productos", response_model=List[ProductoTop])
def top_productos(desde: Optional[date] = None, hasta: Optional[date] = None,
                  categoria: Optional[str] = None, limit: int = Query(5, ge=1, le=50)):
    return servicio.top_productos(desde, hasta, categoria, limit)


@router.get("/por-categoria", response_model=List[CategoriaStats])
def por_categoria(desde: Optional[date] = None, hasta: Optional[date] = None,
                  categoria: Optional[str] = None):
    return servicio.por_categoria(desde, hasta, categoria)


@router.get("/top-clientes", response_model=List[ClienteTop])
def top_clientes(desde: Optional[date] = None, hasta: Optional[date] = None,
                 categoria: Optional[str] = None, limit: int = Query(5, ge=1, le=50)):
    return servicio.top_clientes(desde, hasta, categoria, limit)
