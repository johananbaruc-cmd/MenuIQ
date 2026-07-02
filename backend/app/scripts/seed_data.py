#!/usr/bin/env python
"""
Script para cargar datos de prueba completos y realistas para MenuIQ
Ejecutar: python -m app.scripts.seed_data_full
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import (
    Restaurante, Usuario, Categoria, Platillo, 
    Ingrediente, Receta, VentaDiaria, AnalisisBCG
)
from app.core.security import get_password_hash
from datetime import datetime, date, timedelta
import random
from decimal import Decimal

def seed_database_full():
    """Carga datos de prueba completos y realistas"""
    db = SessionLocal()
    
    try:
        print("\n🌱 Cargando datos de prueba completos...\n")
        
        # ============================================
        # 1. CREAR RESTAURANTE
        # ============================================
        restaurante = Restaurante(
            name="La Cocina de Doña María",
            tax_id="TAX-987654321",
            address="Calle Principal #456, Colonia Centro, CDMX",
            phone="555-987-6543",
            email="contacto@lacocinadedonamaria.com",
            timezone="America/Mexico_City",
            currency="MXN",
            settings={
                "logo": "https://ejemplo.com/logo.png",
                "color_theme": "terra cotta",
                "horario": {
                    "lunes-viernes": "08:00-22:00",
                    "sabado": "09:00-23:00",
                    "domingo": "09:00-21:00"
                }
            }
        )
        db.add(restaurante)
        db.flush()
        print(f"   ✅ Restaurante: {restaurante.name}")
        
        # ============================================
        # 2. CREAR USUARIOS
        # ============================================
        usuarios_data = [
            {
                "email": "admin@cocinadonamaria.com",
                "password": "Admin123!",
                "full_name": "María González",
                "role": "owner"
            },
            {
                "email": "gerente@cocinadonamaria.com",
                "password": "Gerente123!",
                "full_name": "Carlos López",
                "role": "admin"
            },
            {
                "email": "cocina@cocinadonamaria.com",
                "password": "Cocina123!",
                "full_name": "Ana Martínez",
                "role": "waiter"
            },
            {
                "email": "mesero@cocinadonamaria.com",
                "password": "Mesero123!",
                "full_name": "Pedro Sánchez",
                "role": "waiter"
            }
        ]
        
        usuarios = []
        for user_data in usuarios_data:
            usuario = Usuario(
                restaurant_id=restaurante.id,
                email=user_data["email"],
                password_hash=get_password_hash(user_data["password"]),
                full_name=user_data["full_name"],
                role=user_data["role"],
                is_active=True,
                last_login=datetime.now() - timedelta(days=random.randint(0, 10))
            )
            db.add(usuario)
            db.flush()
            usuarios.append(usuario)
            print(f"   ✅ Usuario: {usuario.email} ({usuario.role}) - Password: {user_data['password']}")
        
        # ============================================
        # 3. CREAR CATEGORÍAS
        # ============================================
        categorias_data = [
            {"name": "🥗 Entradas", "description": "Aperitivos y entradas frías/calientes", "display_order": 1},
            {"name": "🍖 Platos Fuertes", "description": "Platillos principales de la casa", "display_order": 2},
            {"name": "🍝 Pastas", "description": "Pastas y risottos", "display_order": 3},
            {"name": "🥩 Carnes", "description": "Cortes y parrilla", "display_order": 4},
            {"name": "🐟 Mariscos", "description": "Pescados y mariscos", "display_order": 5},
            {"name": "🥗 Ensaladas", "description": "Ensaladas frescas", "display_order": 6},
            {"name": "🍰 Postres", "description": "Dulces y postres", "display_order": 7},
            {"name": "🥤 Bebidas", "description": "Bebidas y refrescos", "display_order": 8},
        ]
        
        categorias = []
        for cat_data in categorias_data:
            categoria = Categoria(
                restaurant_id=restaurante.id,
                is_active=True,
                **cat_data
            )
            db.add(categoria)
            db.flush()
            categorias.append(categoria)
            print(f"   ✅ Categoría: {categoria.name}")
        
        # ============================================
        # 4. CREAR INGREDIENTES
        # ============================================
        ingredientes_data = [
            # Carnes
            {"name": "Filete de Res", "unit": "kg", "unit_cost": 320.00, "current_stock": 50, "min_stock": 10, "supplier": "Carnes Selectas SA"},
            {"name": "Pechuga de Pollo", "unit": "kg", "unit_cost": 180.00, "current_stock": 40, "min_stock": 8, "supplier": "Avícola La Granja"},
            {"name": "Cerdo", "unit": "kg", "unit_cost": 200.00, "current_stock": 30, "min_stock": 5, "supplier": "Carnes Selectas SA"},
            {"name": "Chorizo", "unit": "kg", "unit_cost": 250.00, "current_stock": 20, "min_stock": 3, "supplier": "Carnes Selectas SA"},
            {"name": "Salchicha", "unit": "kg", "unit_cost": 120.00, "current_stock": 25, "min_stock": 5, "supplier": "Carnes Selectas SA"},
            
            # Mariscos
            {"name": "Camarón", "unit": "kg", "unit_cost": 380.00, "current_stock": 20, "min_stock": 5, "supplier": "Pesquería El Mar"},
            {"name": "Pescado", "unit": "kg", "unit_cost": 250.00, "current_stock": 15, "min_stock": 3, "supplier": "Pesquería El Mar"},
            {"name": "Pulpo", "unit": "kg", "unit_cost": 420.00, "current_stock": 10, "min_stock": 2, "supplier": "Pesquería El Mar"},
            
            # Lácteos
            {"name": "Queso Oaxaca", "unit": "kg", "unit_cost": 160.00, "current_stock": 25, "min_stock": 5, "supplier": "Lácteos La Sierra"},
            {"name": "Crema", "unit": "l", "unit_cost": 55.00, "current_stock": 15, "min_stock": 3, "supplier": "Lácteos La Sierra"},
            {"name": "Mantequilla", "unit": "kg", "unit_cost": 90.00, "current_stock": 20, "min_stock": 4, "supplier": "Lácteos La Sierra"},
            {"name": "Queso Parmesano", "unit": "kg", "unit_cost": 280.00, "current_stock": 10, "min_stock": 2, "supplier": "Lácteos La Sierra"},
            
            # Verduras
            {"name": "Cebolla", "unit": "kg", "unit_cost": 25.00, "current_stock": 30, "min_stock": 5, "supplier": "Verduras Don Pepe"},
            {"name": "Jitomate", "unit": "kg", "unit_cost": 30.00, "current_stock": 35, "min_stock": 5, "supplier": "Verduras Don Pepe"},
            {"name": "Lechuga", "unit": "kg", "unit_cost": 35.00, "current_stock": 20, "min_stock": 3, "supplier": "Verduras Don Pepe"},
            {"name": "Pimiento", "unit": "kg", "unit_cost": 40.00, "current_stock": 15, "min_stock": 3, "supplier": "Verduras Don Pepe"},
            {"name": "Ajo", "unit": "kg", "unit_cost": 60.00, "current_stock": 10, "min_stock": 2, "supplier": "Verduras Don Pepe"},
            {"name": "Papa", "unit": "kg", "unit_cost": 28.00, "current_stock": 40, "min_stock": 10, "supplier": "Verduras Don Pepe"},
            {"name": "Zanahoria", "unit": "kg", "unit_cost": 22.00, "current_stock": 20, "min_stock": 5, "supplier": "Verduras Don Pepe"},
            
            # Granos y pastas
            {"name": "Arroz", "unit": "kg", "unit_cost": 28.00, "current_stock": 40, "min_stock": 10, "supplier": "Granos Selectos"},
            {"name": "Pasta Espagueti", "unit": "kg", "unit_cost": 35.00, "current_stock": 25, "min_stock": 5, "supplier": "Pastas Italianas"},
            {"name": "Frijoles", "unit": "kg", "unit_cost": 30.00, "current_stock": 30, "min_stock": 5, "supplier": "Granos Selectos"},
            
            # Otros
            {"name": "Aceite de Oliva", "unit": "l", "unit_cost": 120.00, "current_stock": 15, "min_stock": 3, "supplier": "Aceites Selectos"},
            {"name": "Salsa Roja", "unit": "l", "unit_cost": 45.00, "current_stock": 20, "min_stock": 5, "supplier": "Salsas Doña María"},
            {"name": "Caldo de Pollo", "unit": "l", "unit_cost": 30.00, "current_stock": 15, "min_stock": 3, "supplier": "Caldos Selectos"},
            {"name": "Harina", "unit": "kg", "unit_cost": 25.00, "current_stock": 30, "min_stock": 5, "supplier": "Harinas Selectas"},
            {"name": "Azúcar", "unit": "kg", "unit_cost": 22.00, "current_stock": 20, "min_stock": 5, "supplier": "Dulces Selectos"},
            
            # Bebidas
            {"name": "Refresco", "unit": "pza", "unit_cost": 15.00, "current_stock": 100, "min_stock": 20, "supplier": "Bebidas Selectas"},
            {"name": "Agua Mineral", "unit": "pza", "unit_cost": 12.00, "current_stock": 80, "min_stock": 15, "supplier": "Agua Selecta"},
        ]
        
        ingredientes = []
        for ing_data in ingredientes_data:
            ingrediente = Ingrediente(
                restaurant_id=restaurante.id,
                **ing_data
            )
            db.add(ingrediente)
            db.flush()
            ingredientes.append(ingrediente)
        
        print(f"   ✅ {len(ingredientes)} ingredientes creados")
        
        # ============================================
        # 5. CREAR PLATILLOS CON DATOS VARIADOS
        # ============================================
        platillos_data = [
            # Entradas (categorias[0])
            {
                "name": "Guacamole con Totopos",
                "description": "Guacamole fresco con totopos de maíz",
                "sale_price": 85.00,
                "preparation_time": 10,
                "is_featured": False,
                "categoria": categorias[0]
            },
            {
                "name": "Quesadillas de Flor de Calabaza",
                "description": "Quesadillas con flor de calabaza y queso Oaxaca",
                "sale_price": 95.00,
                "preparation_time": 15,
                "is_featured": False,
                "categoria": categorias[0]
            },
            {
                "name": "Ceviche de Pescado",
                "description": "Ceviche fresco de pescado con limón y cilantro",
                "sale_price": 120.00,
                "preparation_time": 20,
                "is_featured": True,
                "categoria": categorias[0]
            },
            
            # Platos Fuertes (categorias[1])
            {
                "name": "Mole Poblano con Pollo",
                "description": "Mole poblano tradicional con pechuga de pollo",
                "sale_price": 180.00,
                "preparation_time": 30,
                "is_featured": True,
                "categoria": categorias[1]
            },
            {
                "name": "Chiles Rellenos",
                "description": "Chiles poblanos rellenos de queso y carne",
                "sale_price": 160.00,
                "preparation_time": 25,
                "is_featured": False,
                "categoria": categorias[1]
            },
            {
                "name": "Enchiladas Suizas",
                "description": "Enchiladas con salsa verde, crema y queso",
                "sale_price": 140.00,
                "preparation_time": 20,
                "is_featured": False,
                "categoria": categorias[1]
            },
            
            # Pastas (categorias[2])
            {
                "name": "Espagueti a la Boloñesa",
                "description": "Espagueti con salsa boloñesa casera",
                "sale_price": 130.00,
                "preparation_time": 20,
                "is_featured": False,
                "categoria": categorias[2]
            },
            {
                "name": "Fetuccini Alfredo",
                "description": "Fetuccini con salsa Alfredo y queso parmesano",
                "sale_price": 145.00,
                "preparation_time": 18,
                "is_featured": False,
                "categoria": categorias[2]
            },
            
            # Carnes (categorias[3])
            {
                "name": "Arrachera a la Parrilla",
                "description": "Arrachera con guarnición de frijoles y ensalada",
                "sale_price": 220.00,
                "preparation_time": 25,
                "is_featured": True,
                "categoria": categorias[3]
            },
            {
                "name": "Pechuga de Pollo a la Plancha",
                "description": "Pechuga de pollo con verduras a la plancha",
                "sale_price": 165.00,
                "preparation_time": 20,
                "is_featured": False,
                "categoria": categorias[3]
            },
            
            # Mariscos (categorias[4])
            {
                "name": "Camarones al Ajillo",
                "description": "Camarones salteados con ajo y aceite de oliva",
                "sale_price": 240.00,
                "preparation_time": 20,
                "is_featured": True,
                "categoria": categorias[4]
            },
            {
                "name": "Pescado a la Veracruzana",
                "description": "Pescado con salsa veracruzana",
                "sale_price": 200.00,
                "preparation_time": 25,
                "is_featured": False,
                "categoria": categorias[4]
            },
            
            # Ensaladas (categorias[5])
            {
                "name": "Ensalada César",
                "description": "Ensalada César con pollo y crutones",
                "sale_price": 110.00,
                "preparation_time": 12,
                "is_featured": False,
                "categoria": categorias[5]
            },
            {
                "name": "Ensalada de la Casa",
                "description": "Mezcla de lechugas con aderezo de la casa",
                "sale_price": 85.00,
                "preparation_time": 10,
                "is_featured": False,
                "categoria": categorias[5]
            },
            
            # Postres (categorias[6])
            {
                "name": "Flan Napolitano",
                "description": "Flan con caramelo y crema",
                "sale_price": 70.00,
                "preparation_time": 5,
                "is_featured": False,
                "categoria": categorias[6]
            },
            {
                "name": "Pastel de Chocolate",
                "description": "Pastel de chocolate con ganache",
                "sale_price": 85.00,
                "preparation_time": 5,
                "is_featured": True,
                "categoria": categorias[6]
            },
            
            # Bebidas (categorias[7])
            {
                "name": "Agua de Jamaica",
                "description": "Agua fresca de jamaica",
                "sale_price": 35.00,
                "preparation_time": 2,
                "is_featured": False,
                "categoria": categorias[7]
            },
            {
                "name": "Limonada Natural",
                "description": "Limonada con menta y hierbabuena",
                "sale_price": 40.00,
                "preparation_time": 2,
                "is_featured": False,
                "categoria": categorias[7]
            },
        ]
        
        platillos = []
        for plat_data in platillos_data:
            platillo = Platillo(
                restaurant_id=restaurante.id,
                category_id=plat_data["categoria"].id,
                name=plat_data["name"],
                description=plat_data["description"],
                sale_price=plat_data["sale_price"],
                preparation_time=plat_data["preparation_time"],
                is_available=True,
                is_featured=plat_data["is_featured"],
                sku=f"SKU-{random.randint(1000, 9999)}"
            )
            db.add(platillo)
            db.flush()
            platillos.append(platillo)
        
        print(f"   ✅ {len(platillos)} platillos creados")
        
        # ============================================
        # 6. CREAR RECETAS (relación platillo-ingrediente)
        # ============================================
        recetas_data = []
        
        # Asignar ingredientes a platillos (simplificado)
        for i, platillo in enumerate(platillos):
            # Cada platillo tendrá 2-5 ingredientes
            num_ingredientes = random.randint(2, 5)
            ingredientes_seleccionados = random.sample(ingredientes, min(num_ingredientes, len(ingredientes)))
            
            for ingrediente in ingredientes_seleccionados:
                quantity = round(random.uniform(0.05, 0.5), 2)
                recetas_data.append({
                    "platillo": platillo,
                    "ingrediente": ingrediente,
                    "quantity": quantity,
                    "unit": ingrediente.unit
                })
        
        for rec_data in recetas_data:
            receta = Receta(
                platillo_id=rec_data["platillo"].id,
                ingrediente_id=rec_data["ingrediente"].id,
                quantity=rec_data["quantity"],
                unit=rec_data["unit"]
            )
            db.add(receta)
        
        db.flush()
        print(f"   ✅ {len(recetas_data)} recetas creadas")
        
        # ============================================
        # 7. CREAR VENTAS DIARIAS (últimos 60 días)
        # ============================================
        ventas = []
        today = date.today()
        
        for i in range(60):  # 60 días de datos
            sale_date = today - timedelta(days=i)
            # Variar aleatoriamente días con más/menos ventas
            factor_dia = 1.0
            if sale_date.weekday() in [5, 6]:  # Fin de semana
                factor_dia = 1.5
            if sale_date.weekday() in [0]:  # Lunes
                factor_dia = 0.7
            
            for platillo in platillos[:12]:  # 12 platillos principales
                # Ventas aleatorias con tendencia
                base_ventas = random.randint(1, 15)
                if platillo.is_featured:
                    base_ventas = int(base_ventas * 1.4)
                
                quantity = int(base_ventas * factor_dia)
                if quantity > 0:
                    # Calcular costo estimado (35-45% del precio)
                    costo_aproximado = platillo.sale_price * random.uniform(0.30, 0.45)
                    
                    venta = VentaDiaria(
                        restaurant_id=restaurante.id,
                        platillo_id=platillo.id,
                        sale_date=sale_date,
                        quantity_sold=quantity,
                        total_revenue=quantity * platillo.sale_price,
                        total_cost=quantity * costo_aproximado,
                        total_profit=(quantity * platillo.sale_price) - (quantity * costo_aproximado)
                    )
                    db.add(venta)
                    ventas.append(venta)
        
        db.flush()
        print(f"   ✅ {len(ventas)} ventas diarias creadas (60 días)")
        
        # ============================================
        # 8. CREAR ANÁLISIS BCG
        # ============================================
        # Calcular clasificaciones basadas en ventas y márgenes
        bcg_data = []
        
        for platillo in platillos[:12]:
            # Calcular métricas reales de ventas
            ventas_platillo = [v for v in ventas if v.platillo_id == platillo.id]
            if ventas_platillo:
                total_ventas = sum(v.quantity_sold for v in ventas_platillo)
                total_revenue = sum(v.total_revenue or 0 for v in ventas_platillo)
                total_profit = sum(v.total_profit or 0 for v in ventas_platillo)
                avg_daily = total_ventas / 60
                
                # Margen
                margin_pct = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
                
                # Clasificación
                if margin_pct > 50 and avg_daily > 5:
                    classification = "Estrella"
                elif margin_pct > 50 and avg_daily <= 5:
                    classification = "Rompecabezas"
                elif margin_pct <= 50 and avg_daily > 5:
                    classification = "Caballo"
                else:
                    classification = "Perro"
                
                bcg_data.append({
                    "platillo": platillo,
                    "classification": classification,
                    "market_share": (total_revenue / sum(v.total_revenue or 0 for v in ventas)) * 100 if ventas else 0,
                    "growth_rate": margin_pct,
                    "revenue_contribution": total_revenue,
                    "profit_margin": margin_pct
                })
        
        for data in bcg_data:
            bcg = AnalisisBCG(
                restaurant_id=restaurante.id,
                platillo_id=data["platillo"].id,
                analysis_date=today,
                classification=data["classification"],
                market_share=data["market_share"],
                growth_rate=data["growth_rate"],
                revenue_contribution=data["revenue_contribution"],
                profit_margin=data["profit_margin"],
                recommendations=f"Recomendaciones para {data['platillo'].name}"
            )
            db.add(bcg)
        
        print(f"   ✅ {len(bcg_data)} análisis BCG creados")
        
        # ============================================
        # 9. COMMIT FINAL
        # ============================================
        db.commit()
        print("\n" + "="*60)
        print("✅ DATOS DE PRUEBA COMPLETOS CARGADOS!")
        print("="*60)
        print(f"\n📊 Resumen:")
        print(f"   • Restaurante: 1")
        print(f"   • Usuarios: {len(usuarios)}")
        print(f"   • Categorías: {len(categorias)}")
        print(f"   • Platillos: {len(platillos)}")
        print(f"   • Ingredientes: {len(ingredientes)}")
        print(f"   • Recetas: {len(recetas_data)}")
        print(f"   • Ventas: {len(ventas)}")
        print(f"   • Análisis BCG: {len(bcg_data)}")
        
        print("\n🔑 CREDENCIALES DE PRUEBA:")
        print("="*60)
        for usuario in usuarios:
            print(f"   👤 {usuario.full_name} ({usuario.role})")
            print(f"      Email: {usuario.email}")
            # Buscar la contraseña en usuarios_data
            for ud in usuarios_data:
                if ud["email"] == usuario.email:
                    print(f"      Password: {ud['password']}")
                    break
            print()
        
        print("="*60)
        print("🚀 ¡LISTO PARA PROBAR LA API!")
        print("   Swagger UI: http://localhost:8000/docs")
        print("   Usa las credenciales de arriba para autenticarte")
        print("="*60)
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error cargando datos: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database_full()