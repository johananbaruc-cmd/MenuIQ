from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import date, datetime, timedelta
from decimal import Decimal
import logging

from app.database import get_db
from app.models.venta_diaria import VentaDiaria
from app.models.platillo import Platillo
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user

router = APIRouter()
logger = logging.getLogger(__name__)

# ============================================
# FUNCIONES DE ZONA HORARIA (México UTC-6)
# ============================================

def get_mexico_date():
    """
    Retorna la fecha actual en zona horaria de México (UTC-6)
    Sin horario de verano, ajuste fijo
    """
    now_utc = datetime.utcnow()
    mexico_time = now_utc - timedelta(hours=6)
    return mexico_time.date()

def get_mexico_datetime():
    """
    Retorna el datetime actual en zona horaria de México (UTC-6)
    """
    now_utc = datetime.utcnow()
    mexico_time = now_utc - timedelta(hours=6)
    return mexico_time

def get_mexico_today_str():
    """
    Retorna la fecha actual en formato string YYYY-MM-DD
    """
    return get_mexico_date().isoformat()

# ============================================
# OBTENER VENTAS CON FILTROS (HISTORIAL)
# ============================================
@router.get("/")
def get_ventas(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    platillo_id: Optional[UUID] = Query(None),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener el historial completo de ventas (cada venta es un registro individual)
    """
    query = db.query(VentaDiaria).filter(
        VentaDiaria.restaurant_id == current_user.restaurant_id
    )
    
    if start_date:
        query = query.filter(VentaDiaria.sale_date >= start_date)
    if end_date:
        query = query.filter(VentaDiaria.sale_date <= end_date)
    if platillo_id:
        query = query.filter(VentaDiaria.platillo_id == platillo_id)
    
    ventas = query.order_by(
        VentaDiaria.sale_date.desc(), 
        VentaDiaria.created_at.desc()
    ).all()
    
    # Convertir Decimal a float para JSON
    resultado = []
    for v in ventas:
        # Obtener nombre del platillo
        platillo = db.query(Platillo).filter(Platillo.id == v.platillo_id).first()
        
        resultado.append({
            "id": str(v.id),
            "restaurant_id": str(v.restaurant_id),
            "platillo_id": str(v.platillo_id),
            "platillo_nombre": platillo.name if platillo else "Desconocido",
            "sale_date": v.sale_date.isoformat(),
            "quantity_sold": v.quantity_sold,
            "total_revenue": float(v.total_revenue) if v.total_revenue else 0,
            "total_cost": float(v.total_cost) if v.total_cost else 0,
            "total_profit": float(v.total_profit) if v.total_profit else 0,
            "created_at": v.created_at.isoformat() if v.created_at else None,
            "updated_at": v.updated_at.isoformat() if v.updated_at else None
        })
    
    return {
        "total": len(resultado),
        "ventas": resultado
    }

# ============================================
# REGISTRAR VENTA (SIEMPRE NUEVO REGISTRO)
# ============================================
@router.post("/", status_code=201)
def create_venta(
    platillo_id: UUID = Query(...),
    quantity_sold: int = Query(...),
    sale_date: Optional[date] = Query(None),
    total_cost: Optional[float] = Query(None),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Registrar una nueva venta (siempre crea un nuevo registro)
    La fecha se asigna automáticamente en zona horaria de México
    """
    try:
        logger.info(f"📝 Creando venta - platillo_id: {platillo_id}, quantity: {quantity_sold}")
        
        # Verificar permisos
        if current_user.role not in ["owner", "admin"]:
            raise HTTPException(
                status_code=403,
                detail="No tienes permisos para registrar ventas"
            )
        
        # Verificar que el platillo pertenece al restaurante del usuario
        platillo = db.query(Platillo).filter(
            Platillo.id == platillo_id,
            Platillo.restaurant_id == current_user.restaurant_id,
            Platillo.deleted_at.is_(None)
        ).first()
        
        if not platillo:
            raise HTTPException(status_code=404, detail="Platillo no encontrado")
        
        logger.info(f"✅ Platillo encontrado: {platillo.name}, precio: {platillo.sale_price}")
        
        # 🔥 ASIGNAR FECHA EN ZONA HORARIA DE MÉXICO
        if sale_date is None:
            sale_date = get_mexico_date()
            logger.info(f"📅 Fecha asignada (México UTC-6): {sale_date}")
        else:
            logger.info(f"📅 Fecha recibida: {sale_date}")
        
        # Calcular totales
        sale_price = Decimal(str(platillo.sale_price))
        total_revenue = Decimal(str(quantity_sold)) * sale_price
        
        if total_cost is None:
            total_cost = total_revenue * Decimal('0.35')
        else:
            total_cost = Decimal(str(total_cost))
        
        total_profit = total_revenue - total_cost
        logger.info(f"💰 Revenue: {total_revenue}, Cost: {total_cost}, Profit: {total_profit}")
        
        # 🔥 CREAR NUEVA VENTA (siempre un registro nuevo)
        venta = VentaDiaria(
            restaurant_id=current_user.restaurant_id,
            platillo_id=platillo_id,
            sale_date=sale_date,
            quantity_sold=quantity_sold,
            total_revenue=total_revenue,
            total_cost=total_cost,
            total_profit=total_profit
        )
        db.add(venta)
        db.commit()
        db.refresh(venta)
        
        logger.info(f"✅ Venta registrada con ID: {venta.id}")
        
        return {
            "id": str(venta.id),
            "restaurant_id": str(venta.restaurant_id),
            "platillo_id": str(venta.platillo_id),
            "sale_date": venta.sale_date.isoformat(),
            "quantity_sold": venta.quantity_sold,
            "total_revenue": float(venta.total_revenue) if venta.total_revenue else 0,
            "total_cost": float(venta.total_cost) if venta.total_cost else 0,
            "total_profit": float(venta.total_profit) if venta.total_profit else 0,
            "message": "Venta registrada exitosamente"
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error en create_venta: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error al registrar venta: {str(e)}")

# ============================================
# ACTUALIZAR VENTA (por ID)
# ============================================
@router.put("/{venta_id}")
def update_venta(
    venta_id: UUID,
    quantity_sold: Optional[int] = Query(None),
    total_cost: Optional[float] = Query(None),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Actualizar una venta existente por su ID
    """
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para actualizar ventas"
        )
    
    venta = db.query(VentaDiaria).filter(
        VentaDiaria.id == venta_id,
        VentaDiaria.restaurant_id == current_user.restaurant_id
    ).first()
    
    if not venta:
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    
    if quantity_sold is not None:
        venta.quantity_sold = quantity_sold
        # Recalcular revenue
        platillo = db.query(Platillo).filter(Platillo.id == venta.platillo_id).first()
        if platillo:
            venta.total_revenue = Decimal(str(quantity_sold)) * Decimal(str(platillo.sale_price))
    
    if total_cost is not None:
        venta.total_cost = Decimal(str(total_cost))
    
    if venta.total_revenue and venta.total_cost:
        venta.total_profit = venta.total_revenue - venta.total_cost
    
    db.commit()
    db.refresh(venta)
    
    return {
        "id": str(venta.id),
        "restaurant_id": str(venta.restaurant_id),
        "platillo_id": str(venta.platillo_id),
        "sale_date": venta.sale_date.isoformat(),
        "quantity_sold": venta.quantity_sold,
        "total_revenue": float(venta.total_revenue) if venta.total_revenue else 0,
        "total_cost": float(venta.total_cost) if venta.total_cost else 0,
        "total_profit": float(venta.total_profit) if venta.total_profit else 0
    }

# ============================================
# ELIMINAR VENTA
# ============================================
@router.delete("/{venta_id}", status_code=204)
def delete_venta(
    venta_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Eliminar una venta
    """
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para eliminar ventas"
        )
    
    venta = db.query(VentaDiaria).filter(
        VentaDiaria.id == venta_id,
        VentaDiaria.restaurant_id == current_user.restaurant_id
    ).first()
    
    if not venta:
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    
    db.delete(venta)
    db.commit()
    return None

# ============================================
# RESUMEN DE VENTAS (CON AGREGACIÓN)
# ============================================
@router.get("/resumen/")
def get_resumen_ventas(
    days: int = Query(30, ge=1, le=365),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener resumen de ventas de los últimos N días (agrupado por platillo)
    """
    fecha_inicio = get_mexico_date() - timedelta(days=days)
    logger.info(f"📅 Resumen desde: {fecha_inicio} hasta: {get_mexico_date()}")
    
    ventas = db.query(VentaDiaria).filter(
        VentaDiaria.restaurant_id == current_user.restaurant_id,
        VentaDiaria.sale_date >= fecha_inicio
    ).all()
    
    # Calcular totales generales
    total_ventas = sum(v.quantity_sold for v in ventas)
    total_ingresos = sum(v.total_revenue or 0 for v in ventas)
    total_costo = sum(v.total_cost or 0 for v in ventas)
    total_ganancia = sum(v.total_profit or 0 for v in ventas)
    
    # Agrupar por platillo
    platillos_ventas = {}
    for v in ventas:
        platillo_id = str(v.platillo_id)
        if platillo_id not in platillos_ventas:
            platillo = db.query(Platillo).filter(Platillo.id == v.platillo_id).first()
            platillos_ventas[platillo_id] = {
                "nombre": platillo.name if platillo else "Desconocido",
                "cantidad": 0,
                "ingresos": 0,
                "ganancia": 0
            }
        platillos_ventas[platillo_id]["cantidad"] += v.quantity_sold
        platillos_ventas[platillo_id]["ingresos"] += float(v.total_revenue or 0)
        platillos_ventas[platillo_id]["ganancia"] += float(v.total_profit or 0)
    
    # Calcular margen y ordenar
    top_platillos = []
    for p_id, data in platillos_ventas.items():
        margen = (data["ganancia"] / data["ingresos"] * 100) if data["ingresos"] > 0 else 0
        top_platillos.append({
            "nombre": data["nombre"],
            "cantidad": data["cantidad"],
            "ingresos": data["ingresos"],
            "ganancia": data["ganancia"],
            "margen": margen
        })
    
    top_platillos = sorted(top_platillos, key=lambda x: x["cantidad"], reverse=True)[:10]
    
    # Calcular margen promedio
    margen_promedio = (float(total_ganancia) / float(total_ingresos) * 100) if total_ingresos > 0 else 0
    
    return {
        "periodo": f"Últimos {days} días",
        "dias": days,
        "total_ventas": total_ventas,
        "total_ingresos": float(total_ingresos),
        "total_costo": float(total_costo),
        "total_ganancia": float(total_ganancia),
        "margen_promedio": margen_promedio,
        "top_platillos": top_platillos,
        "total_registros": len(ventas)
    }