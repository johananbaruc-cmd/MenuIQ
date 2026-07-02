import apiClient from './client';

export const platillosAPI = {
  // ============================================
  // CATEGORÍAS
  // ============================================
  
  getCategorias: () => {
    console.log('🔍 Fetching categorías...');
    return apiClient.get('/categorias/');
  },
  
  /**
   * 🔥 CORREGIDO: Crear categoría con query params
   * El backend espera los datos en la URL, no en el body
   */
  createCategoria: (data) => {
    console.log('📤 Creando categoría con data:', data);
    
    // Convertir a query params
    const queryParams = new URLSearchParams();
    Object.keys(data).forEach(key => {
      if (data[key] !== null && data[key] !== undefined && data[key] !== '') {
        queryParams.append(key, data[key]);
      }
    });
    
    const url = `/categorias/?${queryParams.toString()}`;
    console.log('📤 URL final:', url);
    
    // Enviar POST sin body (todo en la URL)
    return apiClient.post(url);
  },
  
  /**
   * 🔥 CORREGIDO: Actualizar categoría con query params
   */
  updateCategoria: (id, data) => {
    console.log('📤 Actualizando categoría:', id, data);
    
    // Convertir a query params
    const queryParams = new URLSearchParams();
    Object.keys(data).forEach(key => {
      if (data[key] !== null && data[key] !== undefined && data[key] !== '') {
        queryParams.append(key, data[key]);
      }
    });
    
    const url = `/categorias/${id}/?${queryParams.toString()}`;
    console.log('📤 URL final:', url);
    
    return apiClient.put(url);
  },
  
  deleteCategoria: (id) => {
    console.log('📤 Eliminando categoría:', id);
    return apiClient.delete(`/categorias/${id}`);
  },
  
  // ============================================
  // PLATILLOS
  // ============================================
  
  getPlatillos: (params = {}) => {
    console.log('🔍 Fetching platillos con params:', params);
    
    const queryParams = new URLSearchParams();
    if (params?.category_id) {
      queryParams.append('category_id', params.category_id);
    }
    if (params?.is_available !== undefined && params?.is_available !== null) {
      queryParams.append('is_available', params.is_available);
    }
    if (params?.skip) {
      queryParams.append('skip', params.skip);
    }
    if (params?.limit) {
      queryParams.append('limit', params.limit);
    }
    
    const url = `/platillos/${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
    console.log('📤 URL:', url);
    return apiClient.get(url);
  },
  
  getPlatillo: (id) => {
    console.log('🔍 Fetching platillo:', id);
    return apiClient.get(`/platillos/${id}`);
  },
  
  createPlatillo: (data) => {
    console.log('📤 Creando platillo con data:', data);
    
    const queryParams = new URLSearchParams();
    Object.keys(data).forEach(key => {
      if (data[key] !== null && data[key] !== undefined && data[key] !== '') {
        queryParams.append(key, data[key]);
      }
    });
    
    const url = `/platillos/?${queryParams.toString()}`;
    console.log('📤 URL final:', url);
    return apiClient.post(url);
  },
  
  updatePlatillo: (id, data) => {
    console.log('📤 Actualizando platillo:', id, data);
    
    const queryParams = new URLSearchParams();
    Object.keys(data).forEach(key => {
      if (data[key] !== null && data[key] !== undefined && data[key] !== '') {
        queryParams.append(key, data[key]);
      }
    });
    
    const url = `/platillos/${id}/?${queryParams.toString()}`;
    console.log('📤 URL final:', url);
    return apiClient.put(url);
  },
  
  deletePlatillo: (id) => {
    console.log('📤 Eliminando platillo:', id);
    return apiClient.delete(`/platillos/${id}`);
  },
};