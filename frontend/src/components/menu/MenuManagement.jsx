import React, { useState } from 'react';
import { useApi } from '../../hooks/useApi';
import { platillosAPI } from '../../api/platillos';
import { FaPlus, FaEdit, FaTrash, FaSearch } from 'react-icons/fa';
import toast from 'react-hot-toast';
import CategoriaManager from './CategoriaManager';  // ✅ IMPORTAR
import PlatilloForm from './PlatilloForm';          // ✅ IMPORTAR
import './Menu.css';

export default function MenuManagement() {
  const [activeTab, setActiveTab] = useState('platillos');
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategoria, setSelectedCategoria] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  
  // Cargar categorías
  const { data: categorias, refetch: refetchCategorias, loading: loadingCategorias } = useApi(
    platillosAPI.getCategorias
  );
  
  // Cargar platillos
  const { data: platillos, refetch: refetchPlatillos, loading: loadingPlatillos } = useApi(
    () => platillosAPI.getPlatillos({ 
      categoria_id: selectedCategoria || undefined 
    })
  );

  console.log('📊 Categorías:', categorias);
  console.log('📊 Platillos:', platillos);

  // Filtrar platillos por búsqueda
  const filteredPlatillos = platillos?.filter(p => 
    p.name?.toLowerCase().includes(searchTerm.toLowerCase())
  ) || [];

  if (loadingCategorias || loadingPlatillos) {
    return (
      <div className="menu-container">
        <div className="loading-state">
          <p>Cargando datos del menú...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="menu-container">
      {/* Header */}
      <div className="menu-header">
        <div>
          <h1>🍽️ Gestión de Menú</h1>
          <p>Administra tus categorías y platillos</p>
        </div>
        <button 
          className="btn-primary"
          onClick={() => {
            setEditingItem(null);
            setShowModal(true);
          }}
        >
          <FaPlus /> Nuevo Platillo
        </button>
      </div>

      {/* Tabs */}
      <div className="menu-tabs">
        <button 
          className={`tab ${activeTab === 'platillos' ? 'active' : ''}`}
          onClick={() => setActiveTab('platillos')}
        >
          📋 Platillos ({platillos?.length || 0})
        </button>
        <button 
          className={`tab ${activeTab === 'categorias' ? 'active' : ''}`}
          onClick={() => setActiveTab('categorias')}
        >
          📂 Categorías ({categorias?.length || 0})
        </button>
      </div>

      {/* Contenido */}
      <div className="menu-content">
        {activeTab === 'platillos' ? (
          <PlatilloList 
            platillos={filteredPlatillos}
            categorias={categorias}
            searchTerm={searchTerm}
            setSearchTerm={setSearchTerm}
            selectedCategoria={selectedCategoria}
            setSelectedCategoria={setSelectedCategoria}
            onEdit={(platillo) => {
              setEditingItem(platillo);
              setShowModal(true);
            }}
            onDelete={async (id) => {
              if (window.confirm('¿Eliminar este platillo?')) {
                try {
                  await platillosAPI.deletePlatillo(id);
                  toast.success('Platillo eliminado');
                  refetchPlatillos();
                } catch (error) {
                  toast.error(error.response?.data?.detail || 'Error al eliminar');
                }
              }
            }}
          />
        ) : (
          <CategoriaManager 
            categorias={categorias}
            refetch={() => {
              refetchCategorias();
              refetchPlatillos();
            }}
          />
        )}
      </div>

      {/* Modal de Platillo */}
      {showModal && (
        <PlatilloForm 
          platillo={editingItem}
          categorias={categorias}
          onClose={() => {
            setShowModal(false);
            setEditingItem(null);
          }}
          onSave={() => {
            refetchPlatillos();
            setShowModal(false);
            setEditingItem(null);
          }}
        />
      )}
    </div>
  );
}

// ============================================
// SUBCOMPONENTE: LISTA DE PLATILLOS
// ============================================
function PlatilloList({ 
  platillos, 
  categorias, 
  searchTerm, 
  setSearchTerm,
  selectedCategoria,
  setSelectedCategoria,
  onEdit,
  onDelete
}) {
  return (
    <div className="platillo-list">
      {/* Filtros */}
      <div className="filters-bar">
        <div className="search-wrapper">
          <FaSearch className="search-icon" />
          <input
            type="text"
            placeholder="Buscar platillo..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
        </div>
        <select 
          className="filter-select"
          value={selectedCategoria}
          onChange={(e) => {
            console.log('🔄 Cambiando filtro a:', e.target.value);
            setSelectedCategoria(e.target.value);
          }}
        >
          <option value="">Todas las categorías</option>
          {categorias?.map(cat => (
            <option key={cat.id} value={cat.id}>{cat.name}</option>
          ))}
        </select>
      </div>

      {/* Tabla */}
      {platillos.length === 0 ? (
        <div className="empty-state">
          <p>No hay platillos registrados</p>
          <p className="empty-hint">Crea tu primer platillo usando el botón "Nuevo Platillo"</p>
        </div>
      ) : (
        <table className="platillos-table">
          <thead>
            <tr>
              <th>Nombre</th>
              <th>Categoría</th>
              <th>Precio</th>
              <th>Estado</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {platillos.map((platillo) => {
              const categoria = categorias?.find(c => c.id === platillo.category_id);
              return (
                <tr key={platillo.id}>
                  <td className="platillo-name">
                    <span className="platillo-icon">🍽️</span>
                    {platillo.name}
                  </td>
                  <td>{categoria?.name || 'Sin categoría'}</td>
                  <td>${Number(platillo.sale_price).toFixed(2)}</td>
                  <td>
                    <span className={`status-badge ${platillo.is_available ? 'active' : 'inactive'}`}>
                      {platillo.is_available ? 'Disponible' : 'No disponible'}
                    </span>
                  </td>
                  <td className="actions-cell">
                    <button 
                      className="action-btn edit"
                      onClick={() => onEdit(platillo)}
                      title="Editar"
                    >
                      <FaEdit />
                    </button>
                    <button 
                      className="action-btn delete"
                      onClick={() => onDelete(platillo.id)}
                      title="Eliminar"
                    >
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