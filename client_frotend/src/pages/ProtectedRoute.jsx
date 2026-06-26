import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import AuthLoadingSpinner from './AuthLoadingSpinner';

const ProtectedRoute = ({
  permission,
  children,
  redirectTo = '/login'
}) => {
  const { isAuthenticated, isLoading, hasPermission, hasAnyPermission } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return <AuthLoadingSpinner />;
  }

  if (!isAuthenticated) {
    return <Navigate to={redirectTo} state={{ from: location }} replace />;
  }

  // If no specific permission is required, allow any authenticated user
  const noPermissionRequired =
    permission === undefined ||
    permission === null ||
    (typeof permission === 'string' && permission.trim() === '') ||
    (Array.isArray(permission) && permission.length === 0);

  if (noPermissionRequired) {
    return children;
  }

  // If authenticated but lacks required permission(s), redirect to unauthorized page
  const hasAccess = Array.isArray(permission)
    ? hasAnyPermission(permission)
    : hasPermission(permission);

  if (!hasAccess) {
    return <Navigate to="/unauthorized" replace />;
  }

  return children;
};

export default ProtectedRoute;
