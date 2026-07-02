#!/usr/bin/env python
"""
Punto de entrada para la aplicación FastAPI.
Ejecutar: python main.py
"""

import sys
import os

# Agrega la carpeta actual al path de Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn
from app.main import app
from app.config import settings

if __name__ == "__main__":
    print("=" * 50)
    print(f"🚀 Iniciando {settings.APP_NAME} API")
    print(f"📡 Servidor: http://{settings.HOST}:{settings.PORT}")
    print(f"📚 Documentación: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"🔍 Health Check: http://{settings.HOST}:{settings.PORT}/health")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )