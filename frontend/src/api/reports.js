import apiClient from './client';

export const reportsAPI = {
  // Dashboard principal
  getDashboard: (dias = 30) => 
    apiClient.get('/reports/dashboard/', { params: { dias } }),
  
  // Top platillos
  getTopPlatillos: (fechaInicio, fechaFin, limit = 10) =>
    apiClient.get('/reports/top-platillos/', { 
      params: { fecha_inicio: fechaInicio, fecha_fin: fechaFin, limit } 
    }),
  
  // Resumen ejecutivo
  getResumenEjecutivo: () => 
    apiClient.get('/reports/resumen-ejecutivo/'),
};