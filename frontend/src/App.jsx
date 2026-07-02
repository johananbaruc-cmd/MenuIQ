import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { AuthProvider } from './contexts/AuthContext';
import Login from './components/auth/Login';
import Dashboard from './components/dashboard/Dashboard';
import MenuManagement from './components/menu/MenuManagement';
import VentasManagement from './components/ventas/VentasManagement';
import Layout from './components/layout/Layout';
import './styles/global.css';

function App() {
  return (
    <AuthProvider>
      <Router>
        <Toaster 
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#FFFFFF',
              color: '#2D2A3E',
              border: '1px solid #E8E5DD',
              borderRadius: '10px',
              padding: '16px',
            },
          }}
        />
        <Routes>
          <Route path="/" element={<Navigate to="/login" />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Login />} />
          
          <Route path="/dashboard" element={
            <Layout>
              <Dashboard />
            </Layout>
          } />
          <Route path="/menu" element={
            <Layout>
              <MenuManagement />
            </Layout>
          } />
          <Route path="/ventas" element={
            <Layout>
              <VentasManagement />
            </Layout>
          } />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;