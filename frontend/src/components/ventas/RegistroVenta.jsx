import React, { useState, useEffect } from 'react';
import { ventasAPI } from '../../api/ventas';
import { FaSearch, FaPlus, FaTrash } from 'react-icons/fa';
import toast from 'react-hot-toast';
import './Ventas.css';

export default function RegistroVenta({ platillos, onVentaRegistrada, onCancel, isModal = false }) {
  const [selectedPlatillo, setSelectedPlatillo] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [saleDate, setSaleDate] = useState(new Date().toISOString().split('T')[0]);
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [ventasTemp, setVentasTemp] = useState([]);

  // Filtrar platillos por búsqueda
  const filteredPlatillos = platillos?.filter(p => 
    p.name.toLowerCase().includes(searchTerm.toLowerCase())
  ) || [];

  const handleAddVenta = () => {
    if (!selectedPlatillo) {
      toast.error('Selecciona un platillo');
      return;
    }
    if (quantity <= 0) {
      toast.error('La cantidad debe ser mayor a 0');
      return;
    }

    const platillo = platillos?.find(p => p.id === selectedPlatillo);
    if (!platillo) return;

    // Verificar si el platillo ya está en la lista
    const existing = ventasTemp.find(v => v.platillo_id === selectedPlatillo);
    if (existing) {
      setVentasTemp(ventasTemp.map(v => 
        v.platillo_id === selectedPlatillo 
          ? { ...v, quantity: v.quantity + quantity }
          : v
      ));
    } else {
      setVentasTemp([
        ...ventasTemp,
        {
          platillo_id: selectedPlatillo,
          platillo_name: platillo.name,
          sale_price: platillo.sale_price,
          quantity: quantity,
        }
      ]);
    }

    // Resetear selección
    setSelectedPlatillo('');
    setQuantity(1);
    setSearchTerm('');
    toast.success('✅ Platillo agregado');
  };

  const handleRemoveVenta = (platilloId) => {
    setVentasTemp(ventasTemp.filter(v => v.platillo_id !== platilloId));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (ventasTemp.length === 0) {
      toast.error('Agrega al menos un platillo');
      return;
    }

    setLoading(true);
    try {
      // Registrar cada venta
      for (const venta of ventasTemp) {
        // 🔥 DATOS CON LOS NOMBRES CORRECTOS
        const data = {
          platillo_id: venta.platillo_id,
          quantity_sold: venta.quantity,
          sale_date: saleDate,
          // total_cost: null, // Opcional, el backend lo calcula
        };
        console.log('📤 Enviando venta:', data);
        await ventasAPI.createVenta(data);
      }

      toast.success(`✅ ${ventasTemp.length} venta${ventasTemp.length !== 1 ? 's' : ''} registrada${ventasTemp.length !== 1 ? 's' : ''}`);
      setVentasTemp([]);
      onVentaRegistrada();
      
      if (!isModal) {
        setSaleDate(new Date().toISOString().split('T')[0]);
      }
    } catch (error) {
      console.error('❌ Error:', error);
      console.error('❌ Response:', error.response?.data);
      toast.error(error.response?.data?.detail || 'Error al registrar ventas');
    } finally {
      setLoading(false);
    }
  };

  const totalVentas = ventasTemp.reduce((sum, v) => sum + v.quantity, 0);
  const totalIngresos = ventasTemp.reduce((sum, v) => sum + (v.sale_price * v.quantity), 0);

  return (
    <div className={`registro-venta ${isModal ? 'modal-form' : ''}`}>
      {/* Fecha */}
      <div className="form-group">
        <label>📅 Fecha de Venta</label>
        <input
          type="date"
          value={saleDate}
          onChange={(e) => setSaleDate(e.target.value)}
          max={new Date().toISOString().split('T')[0]}
          disabled={loading}
        />
      </div>

      {/* Buscador de platillos */}
      <div className="form-group">
        <label>🔍 Buscar Platillo</label>
        <div className="search-wrapper">
          <FaSearch className="search-icon" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Escribe el nombre del platillo..."
            disabled={loading}
          />
        </div>
      </div>

      {/* Selector de platillo y cantidad */}
      <div className="venta-input-row">
        <div className="form-group" style={{ flex: 2 }}>
          <label>Platillo</label>
          <select
            value={selectedPlatillo}
            onChange={(e) => setSelectedPlatillo(e.target.value)}
            disabled={loading}
          >
            <option value="">Seleccionar platillo</option>
            {filteredPlatillos.map(p => (
              <option key={p.id} value={p.id}>
                {p.name} - ${p.sale_price}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group" style={{ flex: 1 }}>
          <label>Cantidad</label>
          <div className="quantity-control">
            <button 
              type="button"
              onClick={() => setQuantity(Math.max(1, quantity - 1))}
              disabled={loading}
            >
              -
            </button>
            <input
              type="number"
              value={quantity}
              onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
              min="1"
              disabled={loading}
            />
            <button 
              type="button"
              onClick={() => setQuantity(quantity + 1)}
              disabled={loading}
            >
              +
            </button>
          </div>
        </div>

        <button 
          type="button"
          className="btn-add-platillo"
          onClick={handleAddVenta}
          disabled={loading || !selectedPlatillo}
        >
          <FaPlus /> Agregar
        </button>
      </div>

      {/* Lista de ventas temporales */}
      {ventasTemp.length > 0 && (
        <div className="ventas-temp">
          <h4>📋 Platillos a registrar</h4>
          <div className="ventas-temp-list">
            {ventasTemp.map((v, index) => (
              <div key={index} className="venta-temp-item">
                <span className="venta-temp-name">{v.platillo_name}</span>
                <span className="venta-temp-qty">×{v.quantity}</span>
                <span className="venta-temp-price">${(v.sale_price * v.quantity).toFixed(2)}</span>
                <button 
                  className="btn-remove"
                  onClick={() => handleRemoveVenta(v.platillo_id)}
                  disabled={loading}
                >
                  <FaTrash />
                </button>
              </div>
            ))}
          </div>
          <div className="ventas-temp-total">
            <span>Total: {totalVentas} unidades</span>
            <span className="total-ingresos">${totalIngresos.toFixed(2)}</span>
          </div>
        </div>
      )}

      {/* Botones de acción */}
      <div className="modal-actions">
        {onCancel && (
          <button type="button" className="btn-cancel" onClick={onCancel} disabled={loading}>
            Cancelar
          </button>
        )}
        <button 
          type="submit" 
          className="btn-save"
          onClick={handleSubmit}
          disabled={loading || ventasTemp.length === 0}
        >
          {loading ? (
            <>
              <span className="spinner-small"></span>
              Registrando...
            </>
          ) : (
            `Registrar ${ventasTemp.length} venta${ventasTemp.length !== 1 ? 's' : ''}`
          )}
        </button>
      </div>
    </div>
  );
}