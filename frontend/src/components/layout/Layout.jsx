import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { 
  FaHome, 
  FaUtensils, 
  FaUsers, 
  FaChartBar, 
  FaCog,
  FaSignOutAlt,
  FaTachometerAlt,
  FaBoxOpen,
  FaShoppingCart
} from 'react-icons/fa';
import './Layout.css';

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const menuItems = [
    { path: '/dashboard', icon: <FaTachometerAlt />, label: 'Dashboard' },
    { path: '/menu', icon: <FaUtensils />, label: 'Menú' },
    { path: '/ingredientes', icon: <FaBoxOpen />, label: 'Ingredientes' },
    { path: '/ventas', icon: <FaShoppingCart />, label: 'Ventas' },
    { path: '/usuarios', icon: <FaUsers />, label: 'Usuarios' },
    { path: '/reportes', icon: <FaChartBar />, label: 'Reportes' },
    { path: '/configuracion', icon: <FaCog />, label: 'Configuración' },
  ];

  return (
    <div className="layout-container">
      {/* Sidebar */}
      <aside className="layout-sidebar">
        <div className="sidebar-header">
          <h1>🍽️ MenuIQ</h1>
          <span className="sidebar-role">{user?.role || 'Owner'}</span>
        </div>
        <nav className="sidebar-nav">
          {menuItems.map((item) => (
            <Link 
              key={item.path} 
              to={item.path}
              className={({ isActive }) => 
                isActive ? 'sidebar-link active' : 'sidebar-link'
              }
            >
              <span className="sidebar-icon">{item.icon}</span>
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="sidebar-user">
            <div className="user-avatar">👤</div>
            <div className="user-info">
              <p className="user-name">{user?.full_name || 'Usuario'}</p>
              <p className="user-email">{user?.email || ''}</p>
            </div>
          </div>
          <button className="sidebar-logout" onClick={handleLogout}>
            <FaSignOutAlt />
            <span>Cerrar Sesión</span>
          </button>
        </div>
      </aside>

      {/* Contenido principal */}
      <main className="layout-main-content">
        {children}
      </main>
    </div>
  );
}