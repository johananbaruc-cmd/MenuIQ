#!/usr/bin/env python
"""
Script para crear todas las tablas en la base de datos
Ejecutar: python -m app.scripts.create_tables
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base
from app.models import *

def create_tables():
    """Crea todas las tablas"""
    print("🚀 Creando tablas en PostgreSQL...")
    print("📋 Modelos a crear:")
    for table in Base.metadata.tables:
        print(f"   - {table}")
    
    try:
        Base.metadata.create_all(bind=engine)
        print("\n✅ Tablas creadas exitosamente!")
        
        # Verificar tablas creadas
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"\n📊 Total de tablas creadas: {len(tables)}")
        for table in tables:
            print(f"   ✅ {table}")
            
    except Exception as e:
        print(f"❌ Error creando tablas: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    create_tables()