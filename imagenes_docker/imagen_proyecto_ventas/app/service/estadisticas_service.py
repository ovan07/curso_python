from datetime import date
from typing import Optional
import pandas as pd
import polars as pl
from repository.estadisticas_repository import EstadisticasRepository


class EstadisticasService:
    repo = EstadisticasRepository()

    def _filas(self, desde, hasta, categoria):
        # Filas de MySQL con Decimal y las columnas calculadas añadidas
        filas = self.repo.find_lineas(desde, hasta, categoria)
        for f in filas:
            f["precio_unitario"] = float(f["precio_unitario"])
            f["coste"] = float(f["coste"])
            f["ingreso"] = f["cantidad"] * f["precio_unitario"]
            f["beneficio"] = f["cantidad"] * (f["precio_unitario"] - f["coste"])
        return filas

    # ---------- pandas ---------- #
    def resumen(self, desde: Optional[date] = None, hasta: Optional[date] = None,
                categoria: Optional[str] = None):
        df = pd.DataFrame(self._filas(desde, hasta, categoria))
        if df.empty:
            return {"ingresos": 0.0, "beneficio": 0.0, "margen_pct": 0.0, "n_ventas": 0,
                    "unidades": 0, "ticket_medio": 0.0, "clientes_activos": 0}
        ingresos = float(df["ingreso"].sum())
        beneficio = float(df["beneficio"].sum())
        n_ventas = int(df["venta_id"].nunique())
        return {
            "ingresos": round(ingresos, 2),
            "beneficio": round(beneficio, 2),
            "margen_pct": round(beneficio / ingresos * 100, 2),
            "n_ventas": n_ventas,
            "unidades": int(df["cantidad"].sum()),
            "ticket_medio": round(ingresos / n_ventas, 2),
            "clientes_activos": int(df["cliente_id"].nunique()),
        }

    def ventas_mes(self, desde: Optional[date] = None, hasta: Optional[date] = None,
                   categoria: Optional[str] = None):
        df = pd.DataFrame(self._filas(desde, hasta, categoria))
        if df.empty:
            return []
        df["mes"] = df["fecha"].dt.strftime("%Y-%m")
        res = (df.groupby("mes")
                 .agg(ingresos=("ingreso", "sum"),
                      beneficio=("beneficio", "sum"),
                      ventas=("venta_id", "nunique"),
                      unidades=("cantidad", "sum"))
                 .round(2)
                 .reset_index())
        return res.to_dict("records")

    # ---------- Polars ---------- #
    def top_productos(self, desde: Optional[date] = None, hasta: Optional[date] = None,
                      categoria: Optional[str] = None, limit: int = 5):
        filas = self._filas(desde, hasta, categoria)
        if not filas:
            return []
        df = pl.from_dicts(filas)
        return (df.group_by("producto_id", "producto", "categoria")
                  .agg(unidades=pl.col("cantidad").sum(),
                       ingresos=pl.col("ingreso").sum().round(2))
                  .sort(["ingresos", "producto"], descending=[True, False])
                  .head(limit)
                  .to_dicts())

    def por_categoria(self, desde: Optional[date] = None, hasta: Optional[date] = None,
                      categoria: Optional[str] = None):
        filas = self._filas(desde, hasta, categoria)
        if not filas:
            return []
        df = pl.from_dicts(filas)
        return (df.group_by("categoria")
                  .agg(unidades=pl.col("cantidad").sum(),
                       ingresos=pl.col("ingreso").sum(),
                       beneficio=pl.col("beneficio").sum())
                  .with_columns(margen_pct=(pl.col("beneficio") / pl.col("ingresos") * 100).round(2))
                  .with_columns(pl.col("ingresos").round(2), pl.col("beneficio").round(2))
                  .sort("ingresos", descending=True)
                  .to_dicts())

    def top_clientes(self, desde: Optional[date] = None, hasta: Optional[date] = None,
                     categoria: Optional[str] = None, limit: int = 5):
        filas = self._filas(desde, hasta, categoria)
        if not filas:
            return []
        df = pl.from_dicts(filas)
        return (df.group_by("cliente_id", "cliente")
                  .agg(compras=pl.col("venta_id").n_unique(),
                       ingresos=pl.col("ingreso").sum().round(2))
                  .sort(["ingresos", "cliente"], descending=[True, False])
                  .head(limit)
                  .to_dicts())
