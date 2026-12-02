from model.cliente_model import Cliente
from repository.cliente_repository import ClientesRepository


class ClientesService:
    repo = ClientesRepository()

    def alta_cliente(self, cliente: Cliente):
        if self.repo.find_by_email(cliente.email):
            return None
        return self.repo.save(cliente)

    def buscar_clientes(self):
        return self.repo.find_all()

