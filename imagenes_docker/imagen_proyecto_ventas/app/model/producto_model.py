from typing import Optional, Literal
from pydantic import BaseModel, computed_field

IVA = 0.21


class Producto(BaseModel):
    id: Optional[int] = None
    nombre: str
    categoria: str
    tipo: str
    precio: float
    coste: float

    @computed_field
    @property
    def precio_con_iva(self) -> float:
        return round(self.precio * (1 + IVA), 2)

    @computed_field
    @property
    def margen(self) -> float:              # Margen de beneficio en % sobre el precio de venta
        return round((self.precio - self.coste) / self.precio * 100, 2)

    def hay_stock(self, cantidad: int) -> bool:     # Por defecto no hay límite (productos digitales)
        return True

class ProductoFisico(Producto):
    tipo: Literal["fisico"] = "fisico"
    stock: int
    peso_kg: float

    def hay_stock(self, cantidad: int) -> bool:
        return self.stock >= cantidad

class ProductoDigital(Producto):
    tipo: Literal["digital"] = "digital"
    tamano_mb: int
    licencia: str