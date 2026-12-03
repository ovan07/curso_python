from datetime import date
from typing import Optional
from model.ventas_model import Venta, LineaVenta
from model.producto_model import ProductoFisico, ProductoDigital
from repository.ventas_repository import VentasRepository
from repository.productos_repository import ProductosRepository
from repository.cliente_repository import ClientesRepository


class RecursoNoEncontrado(Exception):
    pass


class StockInsuficiente(Exception):
    pass


class VentasService:
    repo = VentasRepository()
    productos_repo = ProductosRepository()
    clientes_repo = ClientesRepository()

    def alta_venta(self, venta: Venta):
        if not self.clientes_repo.find_by_id(venta.cliente_id):
            raise RecursoNoEncontrado(f"El cliente {venta.cliente_id} no existe")

        # Si un producto viene repetido, se suman las cantidades
        cantidades = {}
        for linea in venta.lineas:
            cantidades[linea.producto_id] = cantidades.get(linea.producto_id, 0) + linea.cantidad

        lineas = []
        for producto_id, cantidad in cantidades.items():
            prod = self.productos_repo.find_by_id(producto_id)
            if not prod:
                raise RecursoNoEncontrado(f"El producto {producto_id} no existe")
            producto = ProductoFisico(**prod)
            if not producto.hay_stock(cantidad) and producto.tipo == "fisico":
                raise StockInsuficiente(f"Stock insuficiente de '{producto.nombre}'")
            # el precio se toma siempre de la base de datos, nunca del cliente
            lineas.append(LineaVenta(producto_id=producto_id, cantidad=cantidad,
                                     precio_unitario=producto.precio))

        nueva = Venta(cliente_id=venta.cliente_id, fecha=venta.fecha, lineas=lineas)
        return self.buscar_venta(self.repo.save(nueva))

    def buscar_ventas(self, desde: Optional[date] = None, hasta: Optional[date] = None):
        return [Venta(**v) for v in self.repo.find_all(desde, hasta)]

    def buscar_venta(self, id: int):
        venta = self.repo.find_by_id(id)
        return Venta(**venta) if venta else None
