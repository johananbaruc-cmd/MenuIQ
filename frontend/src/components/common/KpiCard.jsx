import React from 'react';
import './KpiCard.css';

export default function KpiCard({ title, value, icon, color, prefix = '', suffix = '' }) {
  const formattedValue = typeof value === 'number' 
    ? value.toLocaleString('es-MX', { 
        minimumFractionDigits: value % 1 === 0 ? 0 : 2,
        maximumFractionDigits: 2 
      })
    : value;

  return (
    <div className="kpi-card">
      <div className="kpi-icon" style={{ background: color + '20', color }}>
        {icon}
      </div>
      <div className="kpi-content">
        <h4>{title}</h4>
        <p>{prefix}{formattedValue}{suffix}</p>
      </div>
    </div>
  );
}