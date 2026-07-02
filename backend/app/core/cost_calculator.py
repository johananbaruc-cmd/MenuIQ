"""
Calculadora de costos de producción para platillos
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from uuid import UUID
from decimal import Decimal
import logging

from app.models.receta import Receta
from app.models.ingrediente import Ingrediente
from app.models.platillo import Platillo

logger = logging.getLogger(__name__)

def calcular_costo_platillo(db: Session, platillo_id: UUID) -> dict:
    """
    Calcula el costo total de producción de un platillo
    
    Args:
        db: Sesión de base de datos
        platillo_id: UUID del platillo
    
    Returns:
        dict con:
        - total_cost: costo total de producción
        - ingredientes: lista de ingredientes con sus costos
        - margin: margen de ganancia (si hay precio de venta)
    """
    # Obtener el platillo
    platillo = db.query(Platillo).filter(
        Platillo.id == platillo_id,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if not platillo:
        raise ValueError("Platillo no encontrado")
    
    # Obtener todos los ingredientes de la receta
    recetas = db.query(Receta).filter(
        Receta.platillo_id == platillo_id,
        Receta.deleted_at.is_(None)
    ).all()
    
    if not recetas:
        return {
            "total_cost": Decimal('0.00'),
            "ingredientes": [],
            "margin": None,
            "margin_percentage": None,
            "platillo": platillo.name
        }
    
    # Calcular costo total
    total_cost = Decimal('0.00')
    ingredientes_detalle = []
    
    for receta in recetas:
        ingrediente = db.query(Ingrediente).filter(
            Ingrediente.id == receta.ingrediente_id,
            Ingrediente.deleted_at.is_(None)
        ).first()
        
        if not ingrediente:
            continue
        
        # Calcular costo de este ingrediente
        costo_ingrediente = Decimal(str(receta.quantity)) * Decimal(str(ingrediente.unit_cost))
        total_cost += costo_ingrediente
        
        ingredientes_detalle.append({
            "ingrediente_id": str(ingrediente.id),
            "nombre": ingrediente.name,
            "cantidad": float(receta.quantity),
            "unidad": receta.unit,
            "costo_unitario": float(ingrediente.unit_cost),
            "costo_total": float(costo_ingrediente)
        })
    
    # Calcular margen de ganancia
    margen = None
    margen_porcentaje = None
    
    if platillo.sale_price and total_cost > 0:
        margen = float(platillo.sale_price) - float(total_cost)
        margen_porcentaje = (margen / float(platillo.sale_price)) * 100
    
    return {
        "platillo_id": str(platillo_id),
        "platillo": platillo.name,
        "total_cost": float(total_cost),
        "ingredientes": ingredientes_detalle,
        "sale_price": float(platillo.sale_price) if platillo.sale_price else None,
        "margin": margen,
        "margin_percentage": margen_porcentaje
    }

def calcular_costo_platillos_restaurante(db: Session, restaurant_id: UUID) -> list:
    """
    Calcula el costo de todos los platillos de un restaurante
    
    Args:
        db: Sesión de base de datos
        restaurant_id: UUID del restaurante
    
    Returns:
        Lista de diccionarios con costos de cada platillo
    """
    # Obtener todos los platillos del restaurante
    platillos = db.query(Platillo).filter(
        Platillo.restaurant_id == restaurant_id,
        Platillo.deleted_at.is_(None)
    ).all()
    
    resultados = []
    for platillo in platillos:
        try:
            costo = calcular_costo_platillo(db, platillo.id)
            resultados.append(costo)
        except Exception as e:
            logger.error(f"Error calculando costo para {platillo.id}: {str(e)}")
            continue
    
    return resultados

def actualizar_costo_platillo(db: Session, platillo_id: UUID) -> bool:
    """
    Actualiza el campo de costo en el platillo (si existe)
    
    Args:
        db: Sesión de base de datos
        platillo_id: UUID del platillo
    
    Returns:
        bool: True si se actualizó correctamente
    """
    try:
        costo = calcular_costo_platillo(db, platillo_id)
        
        # Si tienes un campo 'production_cost' en Platillo, actualízalo
        # platillo = db.query(Platillo).filter(Platillo.id == platillo_id).first()
        # if platillo:
        #     platillo.production_cost = costo["total_cost"]
        #     db.commit()
        
        return True
    except Exception as e:
        logger.error(f"Error actualizando costo: {str(e)}")
        return False