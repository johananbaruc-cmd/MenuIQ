import { useState, useEffect } from 'react';
import toast from 'react-hot-toast';

export function useApi(apiFunction, options = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const { showToast = true, initialFetch = true } = options;

  const execute = async (...args) => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFunction(...args);
      setData(response.data);
      return response.data;
    } catch (err) {
      setError(err);
      if (showToast) {
        toast.error(err.response?.data?.detail || 'Error al cargar datos');
      }
      throw err;
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialFetch) {
      execute();
    }
  }, []);

  return { data, loading, error, execute, refetch: execute };
}