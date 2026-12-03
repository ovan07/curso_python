from fastapi import FastAPI
from controller import clientes_controller, productos_controller, ventas_controller, estadisticas_controller
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="API Tienda")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(clientes_controller.router)
app.include_router(productos_controller.router)
app.include_router(ventas_controller.router)
app.include_router(estadisticas_controller.router)
