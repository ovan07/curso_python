from pydantic import BaseModel


class Resumen(BaseModel):
    ingresos: float
    beneficio: float
    margen_pct: float
    n_ventas: int
    unidades: int
    ingreso_medio: float
    clientes_activos: int


class VentasMes(BaseModel):
    mes: str
    ingresos: float
    beneficio: float
    ventas: int
    unidades: int


class ProductoTop(BaseModel):
    producto_id: int
    producto: str
    categoria: str
    unidades: int
    ingresos: float


class CategoriaStats(BaseModel):
    categoria: str
    unidades: int
    ingresos: float
    beneficio: float
    margen_pct: float


class ClienteTop(BaseModel):
    cliente_id: int
    cliente: str
    compras: int
    ingresos: float
