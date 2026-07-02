import apiClient from './client';

export const ventasAPI = {
  /**
   * Obtener todas las ventas del restaurante
   * @param {Object} params - { start_date, end_date, platillo_id }
   */
  getVentas: (params = {}) => {
    const queryParams = new URLSearchParams();
    if (params?.start_date) queryParams.append('start_date', params.start_date);
    if (params?.end_date) queryParams.append('end_date', params.end_date);
    if (params?.platillo_id) queryParams.append('platillo_id', params.platillo_id);
    
    const url = `/ventas/${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
    return apiClient.get(url);
  },

  /**
   * 🔥 CORREGIDO: Registrar una nueva venta
   * El backend espera los datos en query params, no en el body
   * @param {Object} data - { platillo_id, quantity_sold, sale_date, total_cost }
   */
  createVenta: (data) => {
    console.log('📤 Registrando venta con data:', data);
    
    // Convertir a query params
    const queryParams = new URLSearchParams();
    Object.keys(data).forEach(key => {
      if (data[key] !== null && data[key] !== undefined && data[key] !== '') {
        queryParams.append(key, data[key]);
      }
    });
    
    const url = `/ventas/?${queryParams.toString()}`;
    console.log('📤 URL final:', url);
    
    // Enviar POST sin body (todo en la URL)
    return apiClient.post(url);
  },

  /**
   * Actualizar una venta
   * @param {string} id - UUID de la venta
   * @param {Object} data - { quantity_sold, total_cost }
   */
  updateVenta: (id, data) => {
    console.log('📤 Actualizando venta:', id, data);
    
    const queryParams = new URLSearchParams();
    Object.keys(data).forEach(key => {
      if (data[key] !== null && data[key] !== undefined && data[key] !== '') {
        queryParams.append(key, data[key]);
      }
    });
    
    const url = `/ventas/${id}/?${queryParams.toString()}`;
    console.log('📤 URL final:', url);
    
    return apiClient.put(url);
  },

  /**
   * Eliminar una venta
   * @param {string} id - UUID de la venta
   */
  deleteVenta: (id) => {
    console.log('📤 Eliminando venta:', id);
    return apiClient.delete(`/ventas/${id}`);
  },

  /**
   * Obtener resumen de ventas de los últimos N días
   * @param {number} days - Días a considerar
   */
  getResumen: (days = 30) => {
    return apiClient.get(`/ventas/resumen/?days=${days}`);
  },
};