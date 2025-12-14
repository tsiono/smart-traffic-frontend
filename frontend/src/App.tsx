import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useAuthStore } from './store/authStore';
import { Dashboard } from './components/Dashboard';
import { AuthPage } from './components/auth/AuthPage';
import { ProtectedRoute } from './components/auth/ProtectedRoute';
import { Layout } from './components/layout/Layout';
import { IntersectionsPage } from './components/intersections/IntersectionsPage';
import { AlertsPage } from './components/alerts/AlertsPage';
import { AIModelsPage } from './components/ai/AIModelsPage';
import { TrafficControlPage } from './components/control/TrafficControlPage';
import './index.css';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  const { isAuthenticated, fetchCurrentUser, token } = useAuthStore();

  useEffect(() => {
    if (token && !isAuthenticated) {
      fetchCurrentUser();
    }
  }, [token, isAuthenticated, fetchCurrentUser]);

  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="App">
          <Routes>
            <Route
              path="/login"
              element={
                isAuthenticated ? <Navigate to="/" replace /> : <AuthPage />
              }
            />
            <Route
              path="/*"
              element={
                isAuthenticated ? (
                  <Layout>
                    <Routes>
                      <Route path="/" element={
                        <ProtectedRoute allowedRoles={['admin', 'operator', 'planner']}>
                          <Dashboard />
                        </ProtectedRoute>
                      } />
                      <Route path="/intersections" element={
                        <ProtectedRoute allowedRoles={['admin', 'operator']}>
                          <IntersectionsPage />
                        </ProtectedRoute>
                      } />
                      <Route path="/alerts" element={
                        <ProtectedRoute allowedRoles={['admin', 'operator']}>
                          <AlertsPage />
                        </ProtectedRoute>
                      } />
                      <Route path="/ai-models" element={
                        <ProtectedRoute allowedRoles={['admin', 'planner']}>
                          <AIModelsPage />
                        </ProtectedRoute>
                      } />
                      <Route path="/control" element={
                        <ProtectedRoute allowedRoles={['admin', 'operator']}>
                          <TrafficControlPage />
                        </ProtectedRoute>
                      } />
                      <Route path="*" element={<Navigate to="/" replace />} />
                    </Routes>
                  </Layout>
                ) : (
                  <Navigate to="/login" replace />
                )
              }
            />
          </Routes>
        </div>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
