import React, { useState } from 'react';
import { useApi } from '../../hooks/useApi';
import { ventasAPI } from '../../api/ventas';
import { platillosAPI } from '../../api/platillos';
import { FaPlus, FaChartBar, FaHistory, FaSync } from 'react-icons/fa';
import RegistroVenta from './RegistroVenta';
import HistorialVentas from './HistorialVentas';
import ResumenVentas from './ResumenVentas';
import './Ventas.css';

export default function VentasManagement() {
  const [activeTab, setActiveTab] = useState('registro');
  const [showRegistroModal, setShowRegistroModal] = useState(false);
  const [diasResumen, setDiasResumen] = useState(30);

  // Cargar platillos para el registro
  const { data: platillos, refetch: refetchPlatillos } = useApi(
    platillosAPI.getPlatillos
  );

  // Cargar resumen de ventas
  const { data: resumen, refetch: refetchResumen } = useApi(
    () => ventasAPI.getResumen(diasResumen)
  );

  // 🔥 Cargar historial de ventas (el backend devuelve { total, ventas })
  const { data: historialData, refetch: refetchHistorial } = useApi(
    ventasAPI.getVentas
  );

  const handleVentaRegistrada = () => {
    refetchResumen();
    refetchHistorial();
    setShowRegistroModal(false);
  };

  // 🔥 Extraer el arreglo de ventas
  const historial = historialData?.ventas || historialData || [];

  return (
    <div className="ventas-container">
      {/* Header */}
      <div className="ventas-header">
        <div>
          <h1>💰 Ventas</h1>
          <p>Registra y analiza las ventas de tu restaurante</p>
        </div>
        <div className="ventas-actions">
          <button 
            className="btn-primary"
            onClick={() => setShowRegistroModal(true)}
          >
            <FaPlus /> Registrar Venta
          </button>
          <button 
            className="btn-refresh"
            onClick={() => {
              refetchResumen();
              refetchHistorial();
            }}
            title="Actualizar datos"
          >
            <FaSync />
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="ventas-tabs">
        <button 
          className={`tab ${activeTab === 'registro' ? 'active' : ''}`}
          onClick={() => setActiveTab('registro')}
        >
          <FaPlus /> Registro Rápido
        </button>
        <button 
          className={`tab ${activeTab === 'historial' ? 'active' : ''}`}
          onClick={() => setActiveTab('historial')}
        >
          <FaHistory /> Historial ({Array.isArray(historial) ? historial.length : 0})
        </button>
        <button 
          className={`tab ${activeTab === 'resumen' ? 'active' : ''}`}
          onClick={() => setActiveTab('resumen')}
        >
          <FaChartBar /> Resumen
        </button>
      </div>

      {/* Contenido */}
      <div className="ventas-content">
        {activeTab === 'registro' && (
          <div className="registro-rapido">
            <RegistroVenta 
              platillos={platillos}
              onVentaRegistrada={handleVentaRegistrada}
            />
          </div>
        )}

        {activeTab === 'historial' && (
          <HistorialVentas 
            ventas={historialData}  // 🔥 Pasar los datos completos
            platillos={platillos}
            refetch={refetchHistorial}
          />
        )}

        {activeTab === 'resumen' && (
          <ResumenVentas 
            resumen={resumen}
            diasResumen={diasResumen}
            setDiasResumen={setDiasResumen}
            refetch={refetchResumen}
          />
        )}
      </div>

      {/* Modal de Registro Rápido */}
      {showRegistroModal && (
        <div className="modal-overlay" onClick={() => setShowRegistroModal(false)}>
          <div className="modal-content modal-venta" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div className="modal-header-left">
                <span className="modal-icon">💰</span>
                <div>
                  <h2>Registrar Venta</h2>
                  <p className="modal-subtitle">Ingresa los datos de la venta</p>
                </div>
              </div>
              <button className="modal-close" onClick={() => setShowRegistroModal(false)}>
                ✕
              </button>
            </div>
            <RegistroVenta 
              platillos={platillos}
              onVentaRegistrada={handleVentaRegistrada}
              onCancel={() => setShowRegistroModal(false)}
              isModal={true}
            />
          </div>
        </div>
      )}
    </div>
  );
}