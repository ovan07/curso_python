import pytest
from cursos_service import CursosService, Curso

service = CursosService()

@pytest.fixture
def inicio():
    service.alta_curso(Curso(codigo=11,nombre="Python",tematica="Programacion",precio=100))
    service.alta_curso(Curso(codigo=22,nombre="Chat GPT",tematica="IA",precio=50))
    service.alta_curso(Curso(codigo=33,nombre="Angular",tematica="Web",precio=80))
    service.alta_curso(Curso(codigo=44,nombre="Java",tematica="Programacion",precio=120))

# funciones de test

def test_buscar_curso(inicio):
    assert len(service.buscar_curso("Programacion")) == 2
    assert service.buscar_curso("Web")[0].nombre == "Angular"

def test_eliminar_curso(inicio):
    service.eliminar_curso(22)
    assert len(service.buscar_curso("IA")) == 0