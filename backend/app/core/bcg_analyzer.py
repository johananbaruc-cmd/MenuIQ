"""
Analizador BCG para clasificar platillos según su rentabilidad y popularidad
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from uuid import UUID
from datetime import datetime, timedelta
import logging
from decimal import Decimal

from app.models.platillo import Platillo
from app.models.venta_diaria import VentaDiaria
from app.models.analisis_bcg import AnalisisBCG
from app.core.cost_calculator import calcular_costo_platillo

logger = logging.getLogger(__name__)

def calcular_metricas_platillo(db: Session, platillo_id: UUID, days: int = 30) -> dict:
    """
    Calcula las métricas necesarias para el análisis BCG de un platillo
    
    Args:
        db: Sesión de base de datos
        platillo_id: UUID del platillo
        days: Días a considerar para el análisis
    
    Returns:
        dict con:
        - total_ventas: cantidad total vendida
        - revenue: ingresos totales
        - avg_daily_sales: ventas promedio diarias
        - profit: ganancia total
        - margin_percentage: porcentaje de margen
    """
    fecha_inicio = datetime.now().date() - timedelta(days=days)
    
    # Obtener el platillo
    platillo = db.query(Platillo).filter(
        Platillo.id == platillo_id,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if not platillo:
        raise ValueError("Platillo no encontrado")
    
    # Calcular ventas en el período
    ventas = db.query(VentaDiaria).filter(
        VentaDiaria.platillo_id == platillo_id,
        VentaDiaria.sale_date >= fecha_inicio
    ).all()
    
    total_ventas = sum(v.quantity_sold for v in ventas)
    total_revenue = sum(v.total_revenue or 0 for v in ventas)
    total_cost = sum(v.total_cost or 0 for v in ventas)
    total_profit = sum(v.total_profit or 0 for v in ventas)
    
    # Si no hay ventas, usar costo estimado
    if total_cost == 0 and total_ventas > 0:
        # Calcular costo de producción
        costo_data = calcular_costo_platillo(db, platillo_id)
        costo_unitario = costo_data.get("total_cost", 0)
        total_cost = costo_unitario * total_ventas
        total_profit = total_revenue - total_cost
    
    # Ventas promedio diarias
    days_active = max(1, len(set(v.sale_date for v in ventas)))
    avg_daily_sales = total_ventas / days_active if days_active > 0 else 0
    
    # Margen de ganancia
    margin_percentage = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
    
    return {
        "platillo_id": str(platillo_id),
        "nombre": platillo.name,
        "sale_price": float(platillo.sale_price) if platillo.sale_price else 0,
        "total_ventas": total_ventas,
        "total_revenue": float(total_revenue),
        "total_cost": float(total_cost),
        "total_profit": float(total_profit),
        "avg_daily_sales": float(avg_daily_sales),
        "margin_percentage": float(margin_percentage),
        "days_active": days_active
    }

def calcular_benchmarks(db: Session, restaurant_id: UUID, days: int = 30) -> dict:
    """
    Calcula los benchmarks del restaurante para el análisis BCG
    
    Args:
        db: Sesión de base de datos
        restaurant_id: UUID del restaurante
        days: Días a considerar
    
    Returns:
        dict con:
        - avg_margin: margen promedio
        - avg_sales: ventas promedio
        - top_margin: mejor margen
        - top_sales: mejores ventas
    """
    fecha_inicio = datetime.now().date() - timedelta(days=days)
    
    # Obtener todos los platillos del restaurante
    platillos = db.query(Platillo).filter(
        Platillo.restaurant_id == restaurant_id,
        Platillo.deleted_at.is_(None)
    ).all()
    
    if not platillos:
        return {
            "avg_margin": 0,
            "avg_sales": 0,
            "top_margin": 0,
            "top_sales": 0,
            "total_platillos": 0
        }
    
    margenes = []
    ventas = []
    
    for platillo in platillos:
        try:
            metricas = calcular_metricas_platillo(db, platillo.id, days)
            if metricas["total_ventas"] > 0:
                margenes.append(metricas["margin_percentage"])
                ventas.append(metricas["avg_daily_sales"])
        except Exception as e:
            logger.error(f"Error calculando métricas para {platillo.id}: {str(e)}")
            continue
    
    if not margenes:
        return {
            "avg_margin": 0,
            "avg_sales": 0,
            "top_margin": 0,
            "top_sales": 0,
            "total_platillos": len(platillos)
        }
    
    return {
        "avg_margin": sum(margenes) / len(margenes),
        "avg_sales": sum(ventas) / len(ventas) if ventas else 0,
        "top_margin": max(margenes) if margenes else 0,
        "top_sales": max(ventas) if ventas else 0,
        "total_platillos": len(platillos)
    }

def clasificar_platillo(metricas: dict, benchmarks: dict) -> str:
    """
    Clasifica un platillo según la matriz BCG
    
    Args:
        metricas: Diccionario con métricas del platillo
        benchmarks: Diccionario con benchmarks del restaurante
    
    Returns:
        str: "Estrella", "Caballo", "Rompecabezas" o "Perro"
    """
    margen = metricas["margin_percentage"]
    ventas = metricas["avg_daily_sales"]
    
    margen_promedio = benchmarks.get("avg_margin", 0)
    ventas_promedio = benchmarks.get("avg_sales", 0)
    
    # Clasificación según matriz BCG
    if margen >= margen_promedio and ventas >= ventas_promedio:
        return "Estrella"
    elif margen >= margen_promedio and ventas < ventas_promedio:
        return "Rompecabezas"
    elif margen < margen_promedio and ventas >= ventas_promedio:
        return "Caballo"
    else:
        return "Perro"

def generar_analisis_bcg(db: Session, restaurant_id: UUID, days: int = 30) -> dict:
    """
    Genera el análisis BCG completo para un restaurante
    
    Args:
        db: Sesión de base de datos
        restaurant_id: UUID del restaurante
        days: Días a considerar para el análisis
    
    Returns:
        dict con el análisis completo
    """
    logger.info(f"Generando análisis BCG para restaurante {restaurant_id}")
    
    # Calcular benchmarks del restaurante
    benchmarks = calcular_benchmarks(db, restaurant_id, days)
    
    if benchmarks["total_platillos"] == 0:
        return {
            "status": "error",
            "message": "El restaurante no tiene platillos registrados"
        }
    
    # Obtener todos los platillos del restaurante
    platillos = db.query(Platillo).filter(
        Platillo.restaurant_id == restaurant_id,
        Platillo.deleted_at.is_(None)
    ).all()
    
    resultados = []
    total_ventas = 0
    total_ingresos = 0
    total_ganancia = 0
    
    for platillo in platillos:
        try:
            # Calcular métricas del platillo
            metricas = calcular_metricas_platillo(db, platillo.id, days)
            
            # Clasificar
            clasificacion = clasificar_platillo(metricas, benchmarks)
            
            # Calcular contribución al total
            contribucion_porcentaje = (metricas["total_revenue"] / benchmarks.get("total_revenue", 1)) * 100 if benchmarks.get("total_revenue") else 0
            
            # Guardar en la base de datos
            analisis_bcg = AnalisisBCG(
                restaurant_id=restaurant_id,
                platillo_id=platillo.id,
                analysis_date=datetime.now().date(),
                market_share=contribucion_porcentaje,
                growth_rate=metricas["margin_percentage"],  # Usamos margen como proxy de crecimiento
                classification=clasificacion,
                revenue_contribution=metricas["total_revenue"],
                profit_margin=metricas["margin_percentage"],
                recommendations=generar_recomendacion(clasificacion, metricas)
            )
            db.add(analisis_bcg)
            
            resultados.append({
                "platillo_id": str(platillo.id),
                "nombre": platillo.name,
                "ventas_totales": metricas["total_ventas"],
                "ventas_promedio_diarias": metricas["avg_daily_sales"],
                "ingresos": metricas["total_revenue"],
                "costo": metricas["total_cost"],
                "ganancia": metricas["total_profit"],
                "margen": metricas["margin_percentage"],
                "clasificacion": clasificacion,
                "recomendacion": generar_recomendacion(clasificacion, metricas)
            })
            
            total_ventas += metricas["total_ventas"]
            total_ingresos += metricas["total_revenue"]
            total_ganancia += metricas["total_profit"]
            
        except Exception as e:
            logger.error(f"Error procesando platillo {platillo.id}: {str(e)}")
            continue
    
    # Commit de los cambios
    db.commit()
    
    return {
        "status": "success",
        "restaurant_id": str(restaurant_id),
        "fecha_analisis": datetime.now().date().isoformat(),
        "dias_analizados": days,
        "benchmarks": benchmarks,
        "resumen": {
            "total_platillos": len(resultados),
            "total_ventas": total_ventas,
            "total_ingresos": total_ingresos,
            "total_ganancia": total_ganancia,
            "margen_promedio": (total_ganancia / total_ingresos * 100) if total_ingresos > 0 else 0
        },
        "clasificacion": {
            "Estrella": [r for r in resultados if r["clasificacion"] == "Estrella"],
            "Caballo": [r for r in resultados if r["clasificacion"] == "Caballo"],
            "Rompecabezas": [r for r in resultados if r["clasificacion"] == "Rompecabezas"],
            "Perro": [r for r in resultados if r["clasificacion"] == "Perro"]
        },
        "resultados": resultados
    }

def generar_recomendacion(clasificacion: str, metricas: dict) -> str:
    """
    Genera recomendaciones basadas en la clasificación BCG
    """
    recomendaciones = {
        "Estrella": f"""
        🚀 Estrella: Alto margen y alta popularidad.
        - Mantén la calidad y el precio actual
        - Considera aumentar la promoción
        - Busca oportunidades de expansión
        - Monitorea competencia que pueda copiar el concepto
        """,
        
        "Caballo": f"""
        💰 Caballo: Bajo margen pero alta popularidad.
        - Aumenta el precio entre 5-15%
        - Busca reducir costos de ingredientes
        - Optimiza el proceso de producción
        - Promociona en paquetes combinados
        - Margen actual: {metricas["margin_percentage"]:.1f}%
        """,
        
        "Rompecabezas": f"""
        ❓ Rompecabezas: Alto margen pero baja popularidad.
        - Aumenta la promoción y visibilidad
        - Ofrece degustaciones o muestras
        - Considera ajustar la presentación
        - Entrena al personal para recomendar
        - Ventas diarias: {metricas["avg_daily_sales"]:.1f}
        """,
        
        "Perro": f"""
        🐕 Perro: Bajo margen y baja popularidad.
        - Evalúa si vale la pena mantenerlo
        - Considera cambiar receta o presentación
        - Reduce drásticamente costos si se mantiene
        - Si no mejora en 3 meses, eliminar del menú
        - Costo de producción: ${metricas["total_cost"]:.2f}
        """
    }
    
    return recomendaciones.get(clasificacion, "Sin clasificación específica")