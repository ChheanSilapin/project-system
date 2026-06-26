import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClientProvider } from '@tanstack/react-query';
import queryClient from './config/queryClient';
import { ToastContainer } from 'react-toastify';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import 'react-toastify/dist/ReactToastify.css';
import AppLayout from './components/Layout/AppLayout';
import ProtectedRoute from './pages/ProtectedRoute'; // Renamed ProtectedRoute
import Dashboard from './pages/Dashboard';
import Roles from './pages/Roles';
import RolePermissions from './pages/RolePermissions';
import Users from './pages/Users';
import AuthSettings from './pages/AuthSettings';
import Login from './pages/Login';
import Unauthorized from './pages/Unauthorized';
import NotFound from './pages/NotFound';
import Clients from './pages/client/Clients';
import Developers from './pages/developer/Developers';
import Projects from './pages/project/Projects';
import Profile from './pages/Profile';




function App() {
  return (<><QueryClientProvider client={queryClient}>
    <ThemeProvider>
      <AuthProvider>

        <Router>
          <Routes>
            {/* Protected Dashboard Layout */}
            <Route element={<AppLayout />}>
              <Route
                index
                path="/"
                element={
                  <ProtectedRoute permission="reports:read">
                    <Dashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/clients"
                element={
                  <ProtectedRoute permission="clients:read">
                    <Clients />
                  </ProtectedRoute>
                }
              />

              <Route
                path="/developers"
                element={
                  <ProtectedRoute permission="developers:read">
                    <Developers />
                  </ProtectedRoute>
                }
              />

              <Route
                path="/projects"
                element={
                  <ProtectedRoute permission="projects:read">
                    <Projects />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/roles"
                element={
                  <ProtectedRoute permission="roles:read">
                    <Roles />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/role-permissions"
                element={
                  <ProtectedRoute permission="permissions:read">
                    <RolePermissions />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/users"
                element={
                  <ProtectedRoute permission="users:read">
                    <Users />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/profile"
                element={
                  <ProtectedRoute>
                    <Profile />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/auth/settings"
                element={
                  <ProtectedRoute permission="permissions:read">
                    <AuthSettings />
                  </ProtectedRoute>
                }
              />
            </Route>
            <Route path="/login" element={<Login />} />
            <Route path="/unauthorized" element={<Unauthorized />} />
            <Route path="*" element={<NotFound />} />
          </Routes>

        </Router>
      </AuthProvider>
    </ThemeProvider>
  </QueryClientProvider>
    <ToastContainer
      position="bottom-right"
      autoClose={2000}
      hideProgressBar={false}
      newestOnTop={false}
      closeOnClick={false}
      rtl={false}
      pauseOnFocusLoss
      draggable
      pauseOnHover
      theme="light"
    />
  </>

  );
}

export default App;
