from model.producto_model import Producto, ProductoFisico, ProductoDigital
from repository.productos_repository import ProductosRepository


class ProductosService:
    repo = ProductosRepository()

    def alta_producto(self, producto: ProductoFisico | ProductoDigital):
        if self.repo.find_by_nombre(producto.nombre):
            return None
        if isinstance(producto, ProductoFisico):
            return self.repo.save_fisico(producto)
        elif isinstance(producto, ProductoDigital):
            return self.repo.save_digital(producto)

    def buscar_productos(self):
        return self.repo.find_all()

    def buscar_productos_fisicos(self):
        return self.repo.find_fisicos()

    def buscar_productos_digitales(self):
        return self.repo.find_digitales()