-- Crear extensiones necesarias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Crear esquema (opcional pero buena práctica)
CREATE SCHEMA IF NOT EXISTS menuiq;

-- Dar permisos
GRANT ALL ON SCHEMA menuiq TO menuiq_user;

-- Función para actualizar updated_at automáticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Mensaje de confirmación
DO $$
BEGIN
    RAISE NOTICE '✅ Base de datos MenúIQ inicializada correctamente';
    RAISE NOTICE '📊 Esquema: menuiq';
    RAISE NOTICE '👤 Usuario: menuiq_user';
    RAISE NOTICE '🗄️ Base de datos: menuiq_db';
END $$;