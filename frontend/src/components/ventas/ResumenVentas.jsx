import React from 'react';
import { FaUtensils, FaMoneyBillWave, FaChartLine, FaUsers } from 'react-icons/fa';
import './Ventas.css';

export default function ResumenVentas({ resumen, diasResumen, setDiasResumen, refetch }) {
  if (!resumen) {
    return <div className="loading-state">Cargando resumen...</div>;
  }

  // 🔥 KPIs con valores seguros
  const kpis = [
    {
      title: 'Ventas Totales',
      value: resumen.total_ventas || 0,
      icon: <FaUtensils />,
      color: '#E76F51',
      suffix: ' unidades',
    },
    {
      title: 'Ingresos',
      value: resumen.total_ingresos || 0,
      icon: <FaMoneyBillWave />,
      color: '#2A9D8F',
      prefix: '$',
    },
    {
      title: 'Ganancia',
      value: resumen.total_ganancia || 0,
      icon: <FaChartLine />,
      color: '#E9C46A',
      prefix: '$',
    },
    {
      title: 'Margen Promedio',
      value: resumen.margen_promedio || 0,
      icon: <FaUsers />,
      color: '#457B9D',
      suffix: '%',
    },
  ];

  // 🔥 Obtener top platillos con valores seguros
  const topPlatillos = resumen.top_platillos || [];

  return (
    <div className="resumen-ventas">
      <div className="resumen-controls">
        <label>Período:</label>
        <select 
          value={diasResumen} 
          onChange={(e) => {
            setDiasResumen(Number(e.target.value));
            refetch();
          }}
        >
          <option value={7}>Últimos 7 días</option>
          <option value={15}>Últimos 15 días</option>
          <option value={30}>Últimos 30 días</option>
          <option value={60}>Últimos 60 días</option>
          <option value={90}>Últimos 90 días</option>
        </select>
        <span className="periodo-info">{resumen.periodo || 'Cargando...'}</span>
      </div>

      <div className="kpi-grid">
        {kpis.map((kpi, index) => (
          <div key={index} className="kpi-card">
            <div className="kpi-icon" style={{ background: kpi.color + '20', color: kpi.color }}>
              {kpi.icon}
            </div>
            <div className="kpi-content">
              <h4>{kpi.title}</h4>
              <p>{kpi.prefix}{kpi.value.toLocaleString()}{kpi.suffix}</p>
            </div>
          </div>
        ))}
      </div>

      {/* 🔥 SECCIÓN DE TOP PLATILLOS CON VALORES SEGUROS */}
      <div className="top-platillos">
        <h3>🏆 Top 10 Platillos Más Vendidos</h3>
        {topPlatillos.length === 0 ? (
          <div className="empty-state">
            <p>No hay datos de ventas suficientes</p>
          </div>
        ) : (
          <table className="top-platillos-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Platillo</th>
                <th>Ventas</th>
                <th>Ingresos</th>
                <th>Margen</th>
              </tr>
            </thead>
            <tbody>
              {topPlatillos.map((p, index) => {
                // 🔥 Valores seguros con default
                const nombre = p.nombre || 'Desconocido';
                const cantidad = p.cantidad || 0;
                const ingresos = p.ingresos || 0;
                // 🔥 El backend podría no enviar 'margen', calcularlo si no viene
                const margen = p.margen !== undefined ? p.margen : (resumen.margen_promedio || 0);
                
                return (
                  <tr key={index}>
                    <td className="rank">{index + 1}</td>
                    <td>{nombre}</td>
                    <td>{cantidad}</td>
                    <td>${ingresos.toFixed(2)}</td>
                    <td>
                      <span className={`margin-badge ${margen >= 50 ? 'high' : margen >= 30 ? 'medium' : 'low'}`}>
                        {margen.toFixed(1)}%
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}