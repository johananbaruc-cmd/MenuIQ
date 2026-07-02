import React, { useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { useApi } from '../../hooks/useApi';
import { reportsAPI } from '../../api/reports';
import KpiCard from '../common/KpiCard';
import Spinner from '../common/Spinner';
import { 
  FaUtensils, 
  FaMoneyBillWave, 
  FaChartLine, 
  FaUsers,
  FaTrophy,
  FaExclamationTriangle,
  FaCheckCircle,
  FaStore,
  FaCalendarAlt,
  FaDollarSign,
  FaArrowUp,
  FaArrowDown,
  FaMinus
} from 'react-icons/fa';
import './Dashboard.css';

export default function Dashboard() {
  const { user } = useAuth();
  const [dias, setDias] = useState(30);
  
  const { data: dashboardData, loading, refetch } = useApi(
    () => reportsAPI.getDashboard(dias)
  );

  if (loading) {
    return (
      <div className="dashboard-container">
        <Spinner />
      </div>
    );
  }

  // 🔥 DATOS SEGUROS
  const ventas = dashboardData?.ventas || {};
  const tendencia = dashboardData?.tendencia || { direccion: 'estable', cambio: 0 };
  const topPlatillos = dashboardData?.top_platillos || [];
  const bcgResumen = dashboardData?.bcg_resumen || { Estrella: 0, Caballo: 0, Rompecabezas: 0, Perro: 0 };
  const alertas = dashboardData?.alertas || ['📊 No hay datos disponibles'];
  const menu = dashboardData?.menu || { total_platillos: 0, total_categorias: 0 };

  // 🔥 KPIS PRINCIPALES
  const kpis = [
    {
      title: 'Ventas Totales',
      value: ventas.total || 0,
      icon: <FaUtensils />,
      color: '#E76F51',
      suffix: ' unidades',
    },
    {
      title: 'Ingresos',
      value: ventas.ingresos || 0,
      icon: <FaMoneyBillWave />,
      color: '#2A9D8F',
      prefix: '$',
    },
    {
      title: 'Ganancia Neta',
      value: ventas.ganancia || 0,
      icon: <FaChartLine />,
      color: '#E9C46A',
      prefix: '$',
    },
    {
      title: 'Margen Promedio',
      value: ventas.margen || 0,
      icon: <FaUsers />,
      color: '#457B9D',
      suffix: '%',
    },
  ];

  // 🔥 TENDENCIA ICONO
  const getTendenciaIcon = () => {
    if (tendencia.direccion === 'creciente') return <FaArrowUp style={{ color: '#2A9D8F' }} />;
    if (tendencia.direccion === 'decreciente') return <FaArrowDown style={{ color: '#E63946' }} />;
    return <FaMinus style={{ color: '#6B6882' }} />;
  };

  const getTendenciaColor = () => {
    if (tendencia.direccion === 'creciente') return '#2A9D8F';
    if (tendencia.direccion === 'decreciente') return '#E63946';
    return '#6B6882';
  };

  return (
    <div className="dashboard-container">
      {/* ============================================
          HEADER
          ============================================ */}
      <div className="dashboard-header">
        <div className="dashboard-header-left">
          <div className="header-icon">📊</div>
          <div>
            <h1>Dashboard</h1>
            <p className="welcome-text">
              Bienvenido, <strong>{user?.full_name || 'Usuario'}</strong>
            </p>
            <span className="restaurant-name">
              🏢 {user?.restaurante?.name || 'Tu Restaurante'}
            </span>
          </div>
        </div>
        <div className="dashboard-actions">
          <select 
            value={dias} 
            onChange={(e) => {
              setDias(Number(e.target.value));
              refetch();
            }}
            className="period-selector"
          >
            <option value={7}>Últimos 7 días</option>
            <option value={15}>Últimos 15 días</option>
            <option value={30}>Últimos 30 días</option>
            <option value={60}>Últimos 60 días</option>
            <option value={90}>Últimos 90 días</option>
          </select>
          <button 
            className="btn-refresh" 
            onClick={() => refetch()}
            title="Actualizar datos"
          >
            🔄
          </button>
        </div>
      </div>

      {/* ============================================
          KPIS PRINCIPALES
          ============================================ */}
      <div className="kpi-grid">
        {kpis.map((kpi, index) => (
          <KpiCard key={index} {...kpi} />
        ))}
      </div>

      {/* ============================================
          KPIS SECUNDARIOS
          ============================================ */}
      <div className="kpi-grid-secondary">
        <div className="kpi-card">
          <div className="kpi-icon" style={{ background: '#6B688220', color: '#6B6882' }}>
            <FaStore />
          </div>
          <div className="kpi-content">
            <h4>Platillos</h4>
            <p>{menu.total_platillos || 0}</p>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-icon" style={{ background: '#A8A4B820', color: '#A8A4B8' }}>
            <FaUsers />
          </div>
          <div className="kpi-content">
            <h4>Categorías</h4>
            <p>{menu.total_categorias || 0}</p>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-icon" style={{ background: '#E9C46A20', color: '#E9C46A' }}>
            <FaDollarSign />
          </div>
          <div className="kpi-content">
            <h4>Promedio Diario</h4>
            <p>${(ventas.promedio_diario || 0).toLocaleString()}</p>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-icon" style={{ background: `${getTendenciaColor()}20`, color: getTendenciaColor() }}>
            {getTendenciaIcon()}
          </div>
          <div className="kpi-content">
            <h4>Tendencia</h4>
            <p style={{ color: getTendenciaColor() }}>
              {tendencia.direccion === 'creciente' && 'Subiendo'}
              {tendencia.direccion === 'decreciente' && 'Bajando'}
              {tendencia.direccion === 'estable' && 'Estable'}
              {tendencia.cambio !== 0 && ` (${tendencia.cambio > 0 ? '+' : ''}${tendencia.cambio.toFixed(1)}%)`}
            </p>
          </div>
        </div>
      </div>

      {/* ============================================
          CONTENIDO PRINCIPAL
          ============================================ */}
      <div className="dashboard-content-grid">
        {/* Top Platillos */}
        <div className="chart-card">
          <div className="chart-card-header">
            <h3>🏆 Top 5 Platillos Más Vendidos</h3>
            <span className="badge">{dias} días</span>
          </div>
          {topPlatillos.length > 0 ? (
            <table className="top-platillos-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Platillo</th>
                  <th>Categoría</th>
                  <th>Ventas</th>
                  <th>Ingresos</th>
                  <th>Margen</th>
                </tr>
              </thead>
              <tbody>
                {topPlatillos.map((platillo, index) => (
                  <tr key={index}>
                    <td className="rank">
                      {index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `#${index + 1}`}
                    </td>
                    <td className="platillo-name">
                      <span className="emoji">🍽️</span>
                      {platillo.nombre || 'Desconocido'}
                    </td>
                    <td>{platillo.categoria || 'Sin categoría'}</td>
                    <td>{platillo.total_ventas || 0}</td>
                    <td>${(platillo.total_ingresos || 0).toLocaleString()}</td>
                    <td>
                      <span className={`margin-badge ${(platillo.margen || 0) >= 50 ? 'high' : (platillo.margen || 0) >= 30 ? 'medium' : 'low'}`}>
                        {(platillo.margen || 0).toFixed(1)}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="empty-state">
              <div className="empty-icon">📊</div>
              <p>No hay datos de ventas disponibles</p>
              <p style={{ fontSize: '13px', marginTop: '4px' }}>Registra tus primeras ventas</p>
            </div>
          )}
        </div>

        {/* BCG Resumen */}
        <div className="chart-card">
          <div className="chart-card-header">
            <h3>📊 Matriz BCG</h3>
            <span className="badge">Resumen</span>
          </div>
          <div className="bcg-matrix">
            <div className="bcg-item estrella">
              <span className="bcg-label">⭐ Estrella</span>
              <span className="bcg-count">{bcgResumen.Estrella || 0}</span>
            </div>
            <div className="bcg-item caballo">
              <span className="bcg-label">💰 Caballo</span>
              <span className="bcg-count">{bcgResumen.Caballo || 0}</span>
            </div>
            <div className="bcg-item rompecabezas">
              <span className="bcg-label">❓ Rompecabezas</span>
              <span className="bcg-count">{bcgResumen.Rompecabezas || 0}</span>
            </div>
            <div className="bcg-item perro">
              <span className="bcg-label">🐕 Perro</span>
              <span className="bcg-count">{bcgResumen.Perro || 0}</span>
            </div>
          </div>
          <p style={{ fontSize: '13px', color: '#6B6882', marginTop: '12px', textAlign: 'center' }}>
            Basado en margen de ganancia y popularidad
          </p>
        </div>
      </div>

      {/* ============================================
          ALERTAS
          ============================================ */}
      <div className="alertas-section">
        <h3>🔔 Alertas y Recomendaciones</h3>
        <div className="alertas-grid">
          {alertas.map((alerta, index) => {
            const isWarning = alerta.includes('⚠️') || alerta.includes('📉');
            const isSuccess = alerta.includes('✅');
            const isInfo = alerta.includes('💡') || alerta.includes('📊');
            
            let className = 'info';
            let icon = <FaTrophy />;
            
            if (isWarning) {
              className = 'warning';
              icon = <FaExclamationTriangle />;
            } else if (isSuccess) {
              className = 'success';
              icon = <FaCheckCircle />;
            } else if (isInfo) {
              className = 'info';
              icon = <FaTrophy />;
            }
            
            return (
              <div key={index} className={`alerta-item ${className}`}>
                <span className="alerta-icon">{icon}</span>
                <span>{alerta}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* ============================================
          FOOTER
          ============================================ */}
      <div className="dashboard-footer">
        <p>
          🕐 Datos actualizados: {new Date().toLocaleDateString('es-MX', {
            day: '2-digit',
            month: 'long',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
          })}
        </p>
        <p className="footer-version">MenuIQ v1.0.0 - Owner Dashboard</p>
      </div>
    </div>
  );
}