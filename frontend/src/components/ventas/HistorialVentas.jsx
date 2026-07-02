import React, { useState } from 'react';
import { ventasAPI } from '../../api/ventas';
import { FaSearch, FaEdit, FaTrash, FaEye } from 'react-icons/fa';
import toast from 'react-hot-toast';
import './Ventas.css';

export default function HistorialVentas({ ventas, platillos, refetch }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [fechaInicio, setFechaInicio] = useState('');
  const [fechaFin, setFechaFin] = useState('');
  const [selectedVenta, setSelectedVenta] = useState(null);
  const [showModal, setShowModal] = useState(false);

  // 🔥 Extraer el arreglo de ventas correctamente
  const ventasList = ventas?.ventas || ventas || [];
  console.log('📊 Historial - ventasList:', ventasList.length);

  // Filtrar ventas
  const filteredVentas = ventasList.filter(v => {
    const nombre = v.platillo_nombre?.toLowerCase() || '';
    const matchSearch = nombre.includes(searchTerm.toLowerCase());
    
    if (fechaInicio && v.sale_date < fechaInicio) return false;
    if (fechaFin && v.sale_date > fechaFin) return false;
    
    return matchSearch;
  });

  const handleDelete = async (id) => {
    if (!window.confirm('¿Eliminar esta venta?')) return;
    try {
      await ventasAPI.deleteVenta(id);
      toast.success('✅ Venta eliminada');
      refetch();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Error al eliminar');
    }
  };

  return (
    <div className="historial-ventas">
      {/* Filtros */}
      <div className="filters-bar">
        <div className="search-wrapper">
          <FaSearch className="search-icon" />
          <input
            type="text"
            placeholder="Buscar por platillo..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
        </div>
        <div className="date-filters">
          <input
            type="date"
            value={fechaInicio}
            onChange={(e) => setFechaInicio(e.target.value)}
            className="filter-input"
          />
          <span>a</span>
          <input
            type="date"
            value={fechaFin}
            onChange={(e) => setFechaFin(e.target.value)}
            className="filter-input"
          />
        </div>
        <button className="btn-clear" onClick={() => {
          setSearchTerm('');
          setFechaInicio('');
          setFechaFin('');
        }}>
          Limpiar
        </button>
      </div>

      {/* Contador */}
      <div className="historial-count">
        {filteredVentas.length > 0 ? (
          <span>Mostrando {filteredVentas.length} de {ventasList.length} ventas</span>
        ) : (
          <span>No hay ventas registradas</span>
        )}
      </div>

      {/* Tabla */}
      {filteredVentas.length === 0 ? (
        <div className="empty-state">
          <p>No hay ventas registradas</p>
          <p className="empty-hint">Registra tu primera venta</p>
        </div>
      ) : (
        <table className="ventas-table">
          <thead>
            <tr>
              <th>Fecha</th>
              <th>Platillo</th>
              <th>Cantidad</th>
              <th>Ingreso</th>
              <th>Ganancia</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {filteredVentas.map((venta) => {
              const nombre = venta.platillo_nombre || 'Desconocido';
              return (
                <tr key={venta.id}>
                  <td>{venta.sale_date}</td>
                  <td>{nombre}</td>
                  <td>{venta.quantity_sold}</td>
                  <td>${venta.total_revenue?.toFixed(2) || '0.00'}</td>
                  <td>
                    <span className={`profit-badge ${(venta.total_profit || 0) >= 0 ? 'positive' : 'negative'}`}>
                      ${venta.total_profit?.toFixed(2) || '0.00'}
                    </span>
                  </td>
                  <td className="actions-cell">
                    <button className="action-btn view" title="Ver">
                      <FaEye />
                    </button>
                    <button className="action-btn delete" onClick={() => handleDelete(venta.id)}>
                      <FaTrash />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}