import React, { useState, useEffect } from 'react';
import { platillosAPI } from '../../api/platillos';
import { FaEdit, FaTrash, FaPlus } from 'react-icons/fa';
import toast from 'react-hot-toast';
import { useAuth } from '../../contexts/AuthContext';
import './Menu.css';

export default function CategoriaManager({ categorias, refetch }) {
  const { user } = useAuth();
  const [editingId, setEditingId] = useState(null);
  const [newName, setNewName] = useState('');
  const [showNewForm, setShowNewForm] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(null);
  const [platillos, setPlatillos] = useState([]); // ✅ Estado para platillos
  const [loadingPlatillos, setLoadingPlatillos] = useState(false);

  // ✅ Cargar platillos para contar por categoría
  useEffect(() => {
    const loadPlatillos = async () => {
      setLoadingPlatillos(true);
      try {
        const response = await platillosAPI.getPlatillos();
        setPlatillos(response.data || []);
        console.log('📊 Platillos cargados para conteo:', response.data?.length || 0);
      } catch (error) {
        console.error('❌ Error cargando platillos:', error);
      } finally {
        setLoadingPlatillos(false);
      }
    };
    loadPlatillos();
  }, [categorias]); // Recargar cuando cambian las categorías

  // ✅ Función para contar platillos por categoría
  const contarPlatillosPorCategoria = (categoriaId) => {
    return platillos.filter(p => p.category_id === categoriaId).length;
  };

  const handleCreate = async () => {
    if (!newName.trim()) {
      toast.error('El nombre es requerido');
      return;
    }
    
    setIsLoading(true);
    try {
      const data = {
        restaurant_id: user?.restaurant_id,
        name: newName.trim(),
      };
      
      console.log('📤 Creando categoría con data:', data);
      
      await platillosAPI.createCategoria(data);
      toast.success('✅ Categoría creada');
      setNewName('');
      setShowNewForm(false);
      refetch();
    } catch (error) {
      console.error('❌ Error:', error);
      toast.error(error.response?.data?.detail || 'Error al crear categoría');
    } finally {
      setIsLoading(false);
    }
  };

  const handleUpdate = async (id, name) => {
    if (!name.trim()) {
      toast.error('El nombre es requerido');
      return;
    }
    
    setIsLoading(true);
    try {
      await platillosAPI.updateCategoria(id, { name: name.trim() });
      toast.success('✅ Categoría actualizada');
      setEditingId(null);
      refetch();
    } catch (error) {
      console.error('❌ Error:', error);
      toast.error(error.response?.data?.detail || 'Error al actualizar');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async (id) => {
    setIsLoading(true);
    try {
      await platillosAPI.deleteCategoria(id);
      toast.success('✅ Categoría eliminada');
      setShowDeleteModal(null);
      refetch();
    } catch (error) {
      console.error('❌ Error:', error);
      toast.error(error.response?.data?.detail || 'Error al eliminar');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="categoria-manager">
      <div className="categoria-header">
        <h3>📂 Categorías</h3>
        <button 
          className="btn-secondary"
          onClick={() => setShowNewForm(true)}
          disabled={isLoading}
        >
          <FaPlus /> Nueva Categoría
        </button>
      </div>

      {showNewForm && (
        <div className="categoria-form">
          <input
            type="text"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            placeholder="Nombre de la categoría"
            autoFocus
            disabled={isLoading}
            onKeyDown={(e) => {
              if (e.key === 'Enter') handleCreate();
              if (e.key === 'Escape') {
                setShowNewForm(false);
                setNewName('');
              }
            }}
          />
          <button 
            className="btn-primary" 
            onClick={handleCreate}
            disabled={isLoading || !newName.trim()}
          >
            {isLoading ? 'Guardando...' : 'Guardar'}
          </button>
          <button 
            className="btn-secondary" 
            onClick={() => {
              setShowNewForm(false);
              setNewName('');
            }}
            disabled={isLoading}
          >
            Cancelar
          </button>
        </div>
      )}

      <div className="categoria-list">
        {categorias?.length === 0 ? (
          <div className="empty-state">
            <p>No hay categorías creadas</p>
            <p className="empty-hint">Crea tu primera categoría para organizar tus platillos</p>
          </div>
        ) : (
          categorias?.map(cat => {
            // ✅ Contar platillos usando la lista de platillos
            const totalPlatillos = contarPlatillosPorCategoria(cat.id);
            
            return (
              <div key={cat.id} className="categoria-item">
                {editingId === cat.id ? (
                  <div className="categoria-edit">
                    <input
                      type="text"
                      defaultValue={cat.name}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          handleUpdate(cat.id, e.target.value);
                        }
                        if (e.key === 'Escape') {
                          setEditingId(null);
                        }
                      }}
                      autoFocus
                      disabled={isLoading}
                    />
                    <button 
                      className="btn-primary" 
                      onClick={(e) => {
                        const input = e.target.previousSibling;
                        handleUpdate(cat.id, input.value);
                      }}
                      disabled={isLoading}
                    >
                      💾
                    </button>
                    <button 
                      className="btn-secondary" 
                      onClick={() => setEditingId(null)}
                      disabled={isLoading}
                    >
                      ✕
                    </button>
                  </div>
                ) : (
                  <>
                    <span className="categoria-name">{cat.name}</span>
                    <span className="categoria-count">
                      {loadingPlatillos ? '...' : `${totalPlatillos} ${totalPlatillos === 1 ? 'platillo' : 'platillos'}`}
                    </span>
                    <div className="categoria-actions">
                      <button 
                        className="action-btn edit"
                        onClick={() => setEditingId(cat.id)}
                        title="Editar"
                        disabled={isLoading}
                      >
                        <FaEdit />
                      </button>
                      <button 
                        className="action-btn delete"
                        onClick={() => setShowDeleteModal(cat.id)}
                        title="Eliminar"
                        disabled={isLoading}
                      >
                        <FaTrash />
                      </button>
                    </div>
                  </>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* ✅ MODAL DE CONFIRMACIÓN PARA ELIMINAR (sin alert) */}
      {showDeleteModal && (
        <div className="modal-overlay" onClick={() => setShowDeleteModal(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>⚠️ Eliminar Categoría</h2>
              <button className="modal-close" onClick={() => setShowDeleteModal(null)}>✕</button>
            </div>
            <div className="modal-body">
              <p>¿Estás seguro de que quieres eliminar esta categoría?</p>
              <p className="modal-warning">
                ⚠️ Se eliminarán todos los platillos asociados a esta categoría.
              </p>
            </div>
            <div className="modal-actions">
              <button 
                className="btn-secondary" 
                onClick={() => setShowDeleteModal(null)}
                disabled={isLoading}
              >
                Cancelar
              </button>
              <button 
                className="btn-danger" 
                onClick={() => handleDelete(showDeleteModal)}
                disabled={isLoading}
              >
                {isLoading ? 'Eliminando...' : 'Eliminar'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}