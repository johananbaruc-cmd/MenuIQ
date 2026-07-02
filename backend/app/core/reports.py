"""
Módulo de reportes y estadísticas para MenuIQ
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from datetime import datetime, date, timedelta
from typing import Optional, List, Dict, Any
from uuid import UUID
import logging
from decimal import Decimal

from app.models.venta_diaria import VentaDiaria
from app.models.platillo import Platillo
from app.models.categoria import Categoria
from app.models.analisis_bcg import AnalisisBCG
from app.models.ingrediente import Ingrediente

logger = logging.getLogger(__name__)

def get_ventas_por_periodo(
    db: Session, 
    restaurant_id: UUID,
    fecha_inicio: date,
    fecha_fin: date
) -> Dict[str, Any]:
    """
    Obtiene resumen de ventas para un período específico
    """
    # Ventas del período
    ventas = db.query(VentaDiaria).filter(
        VentaDiaria.restaurant_id == restaurant_id,
        VentaDiaria.sale_date >= fecha_inicio,
        VentaDiaria.sale_date <= fecha_fin
    ).all()
    
    if not ventas:
        return {
            "periodo": {
                "inicio": fecha_inicio.isoformat(),
                "fin": fecha_fin.isoformat()
            },
            "total_ventas": 0,
            "total_ingresos": 0,
            "total_costo": 0,
            "total_ganancia": 0,
            "margen_promedio": 0,
            "promedio_diario": 0,
            "dias_activos": 0
        }
    
    # Estadísticas básicas
    total_ventas = sum(v.quantity_sold for v in ventas)
    total_ingresos = sum(v.total_revenue or 0 for v in ventas)
    total_costo = sum(v.total_cost or 0 for v in ventas)
    total_ganancia = sum(v.total_profit or 0 for v in ventas)
    
    # Días activos
    dias_activos = len(set(v.sale_date for v in ventas))
    
    return {
        "periodo": {
            "inicio": fecha_inicio.isoformat(),
            "fin": fecha_fin.isoformat()
        },
        "dias_activos": dias_activos,
        "total_ventas": total_ventas,
        "total_ingresos": float(total_ingresos),
        "total_costo": float(total_costo),
        "total_ganancia": float(total_ganancia),
        "margen_promedio": float((total_ganancia / total_ingresos * 100) if total_ingresos > 0 else 0),
        "promedio_diario": float(total_ingresos / dias_activos) if dias_activos > 0 else 0
    }

def get_tendencias_ventas(
    db: Session,
    restaurant_id: UUID,
    dias: int = 30
) -> Dict[str, Any]:
    """
    Analiza tendencias de ventas en los últimos N días
    """
    fecha_fin = date.today()
    fecha_inicio = fecha_fin - timedelta(days=dias)
    
    # Ventas diarias
    ventas_diarias = db.query(
        VentaDiaria.sale_date,
        func.sum(VentaDiaria.quantity_sold).label('total_ventas'),
        func.sum(VentaDiaria.total_revenue).label('total_ingresos'),
        func.sum(VentaDiaria.total_profit).label('total_ganancia')
    ).filter(
        VentaDiaria.restaurant_id == restaurant_id,
        VentaDiaria.sale_date >= fecha_inicio
    ).group_by(VentaDiaria.sale_date).order_by(VentaDiaria.sale_date).all()
    
    # Calcular promedios móviles y tendencias
    datos = []
    for dia in ventas_diarias:
        datos.append({
            "fecha": dia.sale_date.isoformat(),
            "ventas": int(dia.total_ventas or 0),
            "ingresos": float(dia.total_ingresos or 0),
            "ganancia": float(dia.total_ganancia or 0)
        })
    
    # Tendencia (comparar primera mitad vs segunda mitad)
    mitad = len(datos) // 2
    tendencia = "estable"
    cambio = 0
    
    if mitad > 0 and len(datos) > 4:
        primera_mitad = sum(d["ventas"] for d in datos[:mitad])
        segunda_mitad = sum(d["ventas"] for d in datos[mitad:])
        
        if segunda_mitad > primera_mitad * 1.1:
            tendencia = "creciente"
            cambio = ((segunda_mitad - primera_mitad) / primera_mitad * 100) if primera_mitad > 0 else 0
        elif segunda_mitad < primera_mitad * 0.9:
            tendencia = "decreciente"
            cambio = ((primera_mitad - segunda_mitad) / primera_mitad * 100) if primera_mitad > 0 else 0
    
    return {
        "periodo": dias,
        "datos": datos[-30:],  # Últimos 30 días
        "tendencia": {
            "direccion": tendencia,
            "cambio_porcentaje": float(cambio)
        },
        "promedio_diario": sum(d["ventas"] for d in datos) / len(datos) if datos else 0,
        "total_ventas": sum(d["ventas"] for d in datos),
        "total_ingresos": sum(d["ingresos"] for d in datos),
        "mejor_dia": max(datos, key=lambda x: x["ventas"]) if datos else None,
        "peor_dia": min(datos, key=lambda x: x["ventas"]) if datos else None
    }

def get_top_platillos(
    db: Session,
    restaurant_id: UUID,
    fecha_inicio: date,
    fecha_fin: date,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """
    Obtiene los platillos más vendidos en un período
    """
    resultados = db.query(
        VentaDiaria.platillo_id,
        func.sum(VentaDiaria.quantity_sold).label('total_ventas'),
        func.sum(VentaDiaria.total_revenue).label('total_ingresos'),
        func.sum(VentaDiaria.total_profit).label('total_ganancia')
    ).filter(
        VentaDiaria.restaurant_id == restaurant_id,
        VentaDiaria.sale_date >= fecha_inicio,
        VentaDiaria.sale_date <= fecha_fin
    ).group_by(VentaDiaria.platillo_id).order_by(
        func.sum(VentaDiaria.quantity_sold).desc()
    ).limit(limit).all()
    
    top_platillos = []
    for r in resultados:
        platillo = db.query(Platillo).filter(Platillo.id == r.platillo_id).first()
        if platillo:
            top_platillos.append({
                "platillo_id": str(platillo.id),
                "nombre": platillo.name,
                "categoria": platillo.categoria.name if platillo.categoria else "Sin categoría",
                "precio": float(platillo.sale_price),
                "total_ventas": int(r.total_ventas or 0),
                "total_ingresos": float(r.total_ingresos or 0),
                "total_ganancia": float(r.total_ganancia or 0),
                "margen": float((r.total_ganancia / r.total_ingresos * 100) if r.total_ingresos else 0)
            })
    
    return top_platillos

def get_ventas_por_categoria(
    db: Session,
    restaurant_id: UUID,
    fecha_inicio: date,
    fecha_fin: date
) -> List[Dict[str, Any]]:
    """
    Análisis de ventas agrupado por categoría
    """
    resultados = db.query(
        Categoria.id,
        Categoria.name,
        func.sum(VentaDiaria.quantity_sold).label('total_ventas'),
        func.sum(VentaDiaria.total_revenue).label('total_ingresos'),
        func.sum(VentaDiaria.total_profit).label('total_ganancia')
    ).join(
        Platillo, Platillo.id == VentaDiaria.platillo_id
    ).join(
        Categoria, Categoria.id == Platillo.category_id
    ).filter(
        VentaDiaria.restaurant_id == restaurant_id,
        VentaDiaria.sale_date >= fecha_inicio,
        VentaDiaria.sale_date <= fecha_fin
    ).group_by(Categoria.id, Categoria.name).all()
    
    categorias = []
    total_general = sum(r.total_ingresos or 0 for r in resultados)
    
    for r in resultados:
        categorias.append({
            "categoria_id": str(r.id),
            "nombre": r.name,
            "total_ventas": int(r.total_ventas or 0),
            "total_ingresos": float(r.total_ingresos or 0),
            "total_ganancia": float(r.total_ganancia or 0),
            "porcentaje_del_total": float((r.total_ingresos / total_general * 100) if total_general > 0 else 0),
            "margen": float((r.total_ganancia / r.total_ingresos * 100) if r.total_ingresos else 0)
        })
    
    return sorted(categorias, key=lambda x: x["total_ingresos"], reverse=True)

def get_analisis_rentabilidad(
    db: Session,
    restaurant_id: UUID,
    fecha_inicio: date,
    fecha_fin: date
) -> Dict[str, Any]:
    """
    Análisis detallado de rentabilidad por platillo
    """
    # Obtener todos los platillos con ventas en el período
    platillos_con_ventas = db.query(
        VentaDiaria.platillo_id,
        func.sum(VentaDiaria.quantity_sold).label('total_ventas'),
        func.sum(VentaDiaria.total_revenue).label('total_ingresos'),
        func.sum(VentaDiaria.total_profit).label('total_ganancia')
    ).filter(
        VentaDiaria.restaurant_id == restaurant_id,
        VentaDiaria.sale_date >= fecha_inicio,
        VentaDiaria.sale_date <= fecha_fin
    ).group_by(VentaDiaria.platillo_id).all()
    
    platillos_analisis = []
    total_ingresos = 0
    total_ganancia = 0
    
    for pv in platillos_con_ventas:
        platillo = db.query(Platillo).filter(Platillo.id == pv.platillo_id).first()
        if not platillo:
            continue
        
        ingresos = pv.total_ingresos or 0
        ganancia = pv.total_ganancia or 0
        margen = (ganancia / ingresos * 100) if ingresos > 0 else 0
        
        total_ingresos += ingresos
        total_ganancia += ganancia
        
        platillos_analisis.append({
            "platillo_id": str(platillo.id),
            "nombre": platillo.name,
            "categoria": platillo.categoria.name if platillo.categoria else "Sin categoría",
            "precio": float(platillo.sale_price),
            "total_ventas": int(pv.total_ventas or 0),
            "ingresos": float(ingresos),
            "ganancia": float(ganancia),
            "margen": float(margen),
            "contribucion_porcentaje": float((ingresos / total_ingresos * 100) if total_ingresos > 0 else 0)
        })
    
    # Ordenar por margen (mejores a peores)
    platillos_analisis = sorted(platillos_analisis, key=lambda x: x["margen"], reverse=True)
    
    # Calcular estadísticas de rentabilidad
    if platillos_analisis:
        margenes = [p["margen"] for p in platillos_analisis]
        mejor_margen = max(margenes)
        peor_margen = min(margenes)
        promedio_margen = sum(margenes) / len(margenes)
    else:
        mejor_margen = peor_margen = promedio_margen = 0
    
    return {
        "resumen": {
            "total_platillos": len(platillos_analisis),
            "total_ingresos": float(total_ingresos),
            "total_ganancia": float(total_ganancia),
            "margen_promedio": float(promedio_margen),
            "mejor_margen": float(mejor_margen),
            "peor_margen": float(peor_margen)
        },
        "platillos": platillos_analisis,
        "recomendaciones": generar_recomendaciones_rentabilidad(platillos_analisis)
    }

def generar_recomendaciones_rentabilidad(platillos: List[Dict]) -> List[str]:
    """
    Genera recomendaciones basadas en el análisis de rentabilidad
    """
    recomendaciones = []
    
    if not platillos:
        return ["No hay suficientes datos para generar recomendaciones"]
    
    # Identificar platillos con bajo margen
    bajo_margen = [p for p in platillos if p["margen"] < 30 and p["total_ventas"] > 10]
    if bajo_margen:
        nombres = [p["nombre"] for p in bajo_margen[:3]]
        recomendaciones.append(f"📉 Los siguientes platillos tienen margen bajo: {', '.join(nombres)}. Considera ajustar precios o reducir costos.")
    
    # Identificar platillos con alto margen pero bajas ventas
    alto_margen_bajas_ventas = [p for p in platillos if p["margen"] > 50 and p["total_ventas"] < 10]
    if alto_margen_bajas_ventas:
        nombres = [p["nombre"] for p in alto_margen_bajas_ventas[:3]]
        recomendaciones.append(f"💡 Platillos con alto margen pero pocas ventas: {', '.join(nombres)}. Considera promocionarlos más.")
    
    # Identificar platillos más vendidos
    top_ventas = sorted(platillos, key=lambda x: x["total_ventas"], reverse=True)[:3]
    if top_ventas:
        nombres = [p["nombre"] for p in top_ventas]
        recomendaciones.append(f"⭐ Tus platillos más vendidos son: {', '.join(nombres)}. Mantén su calidad y promoción.")
    
    # Identificar platillos que no generan ganancia
    sin_ganancia = [p for p in platillos if p["ganancia"] <= 0]
    if sin_ganancia:
        nombres = [p["nombre"] for p in sin_ganancia[:3]]
        recomendaciones.append(f"⚠️ Platillos que no generan ganancia: {', '.join(nombres)}. Evalúa si vale la pena mantenerlos en el menú.")
    
    if not recomendaciones:
        recomendaciones.append("✅ Todos los platillos tienen buen rendimiento. Continúa con la estrategia actual.")
    
    return recomendaciones

def get_dashboard_kpis(
    db: Session,
    restaurant_id: UUID,
    dias: int = 30
) -> Dict[str, Any]:
    """
    Genera KPIs principales para el dashboard
    """
    try:
        fecha_fin = date.today()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        # Ventas del período
        ventas_periodo = get_ventas_por_periodo(db, restaurant_id, fecha_inicio, fecha_fin)
        
        # Top platillos
        top_platillos = get_top_platillos(db, restaurant_id, fecha_inicio, fecha_fin, 5)
        
        # Ventas por categoría
        ventas_categoria = get_ventas_por_categoria(db, restaurant_id, fecha_inicio, fecha_fin)
        
        # Análisis BCG reciente
        bcg_reciente = db.query(AnalisisBCG).filter(
            AnalisisBCG.restaurant_id == restaurant_id
        ).order_by(AnalisisBCG.analysis_date.desc()).limit(10).all()
        
        bcg_resumen = {
            "Estrella": 0,
            "Caballo": 0,
            "Rompecabezas": 0,
            "Perro": 0
        }
        for b in bcg_reciente:
            if b.classification in bcg_resumen:
                bcg_resumen[b.classification] += 1
        
        # 🔥 Tendencias (con manejo seguro)
        tendencias = get_tendencias_ventas(db, restaurant_id, dias)
        
        # 🔥 Obtener cambio de forma segura
        cambio = tendencias.get("tendencia", {}).get("cambio_porcentaje", 0)
        
        return {
            "periodo": dias,
            "fecha_analisis": date.today().isoformat(),
            "ventas": {
                "total": ventas_periodo["total_ventas"],
                "ingresos": ventas_periodo["total_ingresos"],
                "ganancia": ventas_periodo["total_ganancia"],
                "margen": ventas_periodo["margen_promedio"],
                "promedio_diario": ventas_periodo["promedio_diario"]
            },
            "top_platillos": top_platillos[:5],
            "categorias": ventas_categoria[:5],
            "bcg_resumen": bcg_resumen,
            "tendencia": {
                "direccion": tendencias.get("tendencia", {}).get("direccion", "estable"),
                "cambio": cambio  # ✅ AHORA USA LA VARIABLE SEGURA
            },
            "alertas": generar_alertas(ventas_periodo, bcg_resumen, tendencias)
        }
    except Exception as e:
        logger.error(f"Error generando dashboard: {str(e)}")
        import traceback
        traceback.print_exc()
        # 🔥 Devolver un dashboard mínimo en caso de error
        return {
            "periodo": dias,
            "fecha_analisis": date.today().isoformat(),
            "ventas": {
                "total": 0,
                "ingresos": 0,
                "ganancia": 0,
                "margen": 0,
                "promedio_diario": 0
            },
            "top_platillos": [],
            "categorias": [],
            "bcg_resumen": {"Estrella": 0, "Caballo": 0, "Rompecabezas": 0, "Perro": 0},
            "tendencia": {
                "direccion": "estable",
                "cambio": 0
            },
            "alertas": ["⚠️ Error al cargar datos. Intenta más tarde."]
        }

def generar_alertas(ventas: Dict, bcg: Dict, tendencias: Dict) -> List[str]:
    """
    Genera alertas basadas en los KPIs
    """
    alertas = []
    
    # Alerta de ventas bajas
    if ventas["promedio_diario"] < 1000:
        alertas.append("⚠️ Ventas diarias bajas (menos de $1,000). Considera estrategias de promoción.")
    
    # Alerta de margen bajo
    if ventas["margen_promedio"] < 30:
        alertas.append("⚠️ Margen de ganancia bajo (< 30%). Revisa tus costos y precios.")
    
    # Alerta de muchos "Perros" en BCG
    if bcg.get("Perro", 0) > 3:
        alertas.append("⚠️ Tienes varios platillos 'Perro'. Considera eliminarlos o reformularlos.")
    
    # 🔥 Alerta de tendencia decreciente (con manejo seguro)
    tendencia_direccion = tendencias.get("tendencia", {}).get("direccion", "estable")
    tendencia_cambio = tendencias.get("tendencia", {}).get("cambio_porcentaje", 0)
    
    if tendencia_direccion == "decreciente":
        alertas.append(f"📉 Tendencia decreciente en ventas ({tendencia_cambio:.1f}%). Investiga la causa.")
    
    if not alertas:
        alertas.append("✅ Todo en orden. Buen rendimiento general.")
    
    return alertas