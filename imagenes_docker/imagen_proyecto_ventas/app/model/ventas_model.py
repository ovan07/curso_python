from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, computed_field


class LineaVenta(BaseModel):
    producto_id: int
    cantidad: int
    precio_unitario: Optional[float] = None  # lo fija el servicio con el precio del producto

    @computed_field
    @property
    def subtotal(self):
        return round((self.precio_unitario or 0) * self.cantidad, 2)


class Venta(BaseModel):
    id: Optional[int] = None
    cliente_id: int
    fecha: Optional[datetime] = None
    lineas: List[LineaVenta] = Field(min_length=1)

    @computed_field
    @property
    def total(self):
        return round(sum(linea.subtotal for linea in self.lineas), 2)
