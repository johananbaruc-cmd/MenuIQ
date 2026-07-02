import React, { useState, useEffect } from 'react';
import { platillosAPI } from '../../api/platillos';
import toast from 'react-hot-toast';
import { FaTimes, FaSave, FaUtensils, FaTag, FaClock, FaDollarSign, FaBox } from 'react-icons/fa';
import './Menu.css';

export default function PlatilloForm({ platillo, categorias, onClose, onSave }) {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    categoria_id: '',
    name: '',
    description: '',
    sale_price: '',
    preparation_time: '',
    is_available: true,
    sku: '',
  });

  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (platillo) {
      setFormData({
        categoria_id: platillo.category_id || platillo.categoria_id || '',
        name: platillo.name || '',
        description: platillo.description || '',
        sale_price: platillo.sale_price || '',
        preparation_time: platillo.preparation_time || '',
        is_available: platillo.is_available ?? true,
        sku: platillo.sku || '',
      });
    }
    // 🔥 Prevenir scroll cuando el modal está abierto
    document.body.style.overflow = 'hidden';
    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [platillo]);

  const validate = () => {
    const newErrors = {};
    if (!formData.categoria_id) newErrors.categoria_id = 'Selecciona una categoría';
    if (!formData.name.trim()) newErrors.name = 'El nombre es requerido';
    if (!formData.sale_price || parseFloat(formData.sale_price) <= 0) {
      newErrors.sale_price = 'El precio debe ser mayor a 0';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) {
      toast.error('Corrige los campos marcados');
      return;
    }
    
    setLoading(true);
    try {
      const data = {
        categoria_id: formData.categoria_id,
        name: formData.name.trim(),
        description: formData.description?.trim() || null,
        sale_price: parseFloat(formData.sale_price),
        preparation_time: formData.preparation_time ? parseInt(formData.preparation_time) : null,
        is_available: formData.is_available,
        is_featured: false,
        sku: formData.sku?.trim() || null,
      };

      console.log('📤 Enviando datos:', data);

      if (platillo) {
        await platillosAPI.updatePlatillo(platillo.id, data);
        toast.success('✅ Platillo actualizado');
      } else {
        await platillosAPI.createPlatillo(data);
        toast.success('✅ Platillo creado');
      }
      onSave();
    } catch (error) {
      console.error('❌ Error:', error);
      
      if (error.response?.data?.detail) {
        const errores = error.response.data.detail;
        if (Array.isArray(errores)) {
          errores.forEach((err) => {
            const campo = err.loc?.join('.') || 'campo';
            console.error(`❌ ${campo}: ${err.msg}`);
          });
          toast.error(errores[0]?.msg || 'Error al guardar');
        } else {
          toast.error(errores);
        }
      } else {
        toast.error('Error al guardar');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
    }
  };

  // 🔥 Manejar clic en el overlay (fondo)
  const handleOverlayClick = (e) => {
    // Solo cerrar si se hizo clic en el overlay, no en el contenido del modal
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div 
      className="modal-overlay" 
      onClick={handleOverlayClick}
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(45, 42, 62, 0.6)',
        backdropFilter: 'blur(4px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 9999,
        padding: '20px',
        animation: 'fadeIn 0.2s ease',
      }}
    >
      <div 
        className="modal-content modal-platillo"
        style={{
          background: '#FFFFFF',
          borderRadius: '20px',
          maxWidth: '640px',
          width: '100%',
          maxHeight: '90vh',
          overflow: 'auto',
          boxShadow: '0 24px 80px rgba(0, 0, 0, 0.3)',
          animation: 'modalSlideUp 0.3s ease',
        }}
      >
        {/* Header */}
        <div className="modal-header">
          <div className="modal-header-left">
            <span className="modal-icon">🍽️</span>
            <div>
              <h2>{platillo ? '✏️ Editar Platillo' : '➕ Nuevo Platillo'}</h2>
              <p className="modal-subtitle">
                {platillo ? 'Actualiza la información del platillo' : 'Agrega un nuevo platillo al menú'}
              </p>
            </div>
          </div>
          <button className="modal-close" onClick={onClose} title="Cerrar">
            <FaTimes />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="modal-form">
          {/* Nombre y Categoría */}
          <div className="form-row">
            <div className="form-group">
              <label>
                <FaUtensils className="field-icon" />
                Nombre del Platillo *
              </label>
              <input
                type="text"
                name="name"
                value={formData.name}
                onChange={handleChange}
                placeholder="Ej: Tacos al Pastor"
                className={errors.name ? 'error' : ''}
                disabled={loading}
              />
              {errors.name && <span className="field-error">{errors.name}</span>}
            </div>

            <div className="form-group">
              <label>
                <FaTag className="field-icon" />
                Categoría *
              </label>
              <select
                name="categoria_id"
                value={formData.categoria_id}
                onChange={handleChange}
                className={errors.categoria_id ? 'error' : ''}
                disabled={loading}
              >
                <option value="">Seleccionar categoría</option>
                {categorias?.map(cat => (
                  <option key={cat.id} value={cat.id}>{cat.name}</option>
                ))}
              </select>
              {errors.categoria_id && <span className="field-error">{errors.categoria_id}</span>}
            </div>
          </div>

          {/* Descripción */}
          <div className="form-group">
            <label>Descripción</label>
            <textarea
              name="description"
              value={formData.description || ''}
              onChange={handleChange}
              placeholder="Describe el platillo, sus ingredientes principales y características especiales..."
              rows="3"
              disabled={loading}
              className="textarea-description"
            />
          </div>

          {/* Precio y Tiempo */}
          <div className="form-row">
            <div className="form-group">
              <label>
                <FaDollarSign className="field-icon" />
                Precio de Venta *
              </label>
              <div className="input-with-icon">
                <span className="input-prefix">$</span>
                <input
                  type="number"
                  name="sale_price"
                  step="0.01"
                  min="0"
                  value={formData.sale_price}
                  onChange={handleChange}
                  placeholder="0.00"
                  className={errors.sale_price ? 'error' : ''}
                  disabled={loading}
                />
              </div>
              {errors.sale_price && <span className="field-error">{errors.sale_price}</span>}
            </div>

            <div className="form-group">
              <label>
                <FaClock className="field-icon" />
                Tiempo de Preparación
              </label>
              <div className="input-with-icon">
                <input
                  type="number"
                  name="preparation_time"
                  min="0"
                  value={formData.preparation_time || ''}
                  onChange={handleChange}
                  placeholder="15"
                  disabled={loading}
                />
                <span className="input-suffix">min</span>
              </div>
            </div>
          </div>

          {/* SKU y Disponibilidad */}
          <div className="form-row">
            <div className="form-group">
              <label>
                <FaBox className="field-icon" />
                SKU (Código)
              </label>
              <input
                type="text"
                name="sku"
                value={formData.sku || ''}
                onChange={handleChange}
                placeholder="SKU-001"
                disabled={loading}
              />
            </div>

            <div className="form-group form-group-checkbox">
              <label className="checkbox-label">
                <input
                  type="checkbox"
                  name="is_available"
                  checked={formData.is_available}
                  onChange={handleChange}
                  disabled={loading}
                />
                <span className="checkbox-text">Disponible en el menú</span>
              </label>
              <p className="checkbox-hint">
                {formData.is_available 
                  ? '✅ Los clientes podrán ver y pedir este platillo' 
                  : '⛔ Este platillo no estará visible en el menú'}
              </p>
            </div>
          </div>

          {/* Acciones */}
          <div className="modal-actions">
            <button type="button" className="btn-cancel" onClick={onClose} disabled={loading}>
              Cancelar
            </button>
            <button type="submit" className="btn-save" disabled={loading}>
              {loading ? (
                <>
                  <span className="spinner-small"></span>
                  Guardando...
                </>
              ) : (
                <>
                  <FaSave />
                  {platillo ? 'Actualizar Platillo' : 'Crear Platillo'}
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}