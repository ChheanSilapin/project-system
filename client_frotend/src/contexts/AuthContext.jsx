/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { authAPI } from '../api/authApi';
import { setAuthToken, initializeAuthToken } from '../api/axios';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  const setAuthenticatedUser = useCallback((nextUser) => {
    setUser(nextUser);
  }, []);

  const clearAuthState = useCallback(() => {
    setUser(null);
    setAuthToken(null);
  }, []);

  const logout = useCallback(async () => {
    try {
      await authAPI.logout();
    } finally {
      clearAuthState();
    }
  }, [clearAuthState]);

  useEffect(() => {
    let mounted = true;

    (async () => {
      try {
        if (!initializeAuthToken()) return;
        const res = await authAPI.getUser();

        if (mounted) {
          setAuthenticatedUser(res);
        }
      } catch {
        if (mounted) {
          clearAuthState();
        }
      } finally {
        if (mounted) {
          setIsLoading(false);
        }
      }
    })();

    return () => {
      mounted = false;
    };
  }, [clearAuthState, setAuthenticatedUser]);

  const permissions = user?.permissions ?? [];
  const hasRole = useCallback((role) => user?.role?.name === role, [user]);
  const isAdmin = useCallback(() => hasRole('admin'), [hasRole]);

  return (
    <AuthContext.Provider value={{
      user,
      isAuthenticated: Boolean(user),
      isLoading,
      permissions,
      setAuthenticatedUser,
      clearAuthState,
      logout,
      hasPermission: (p) => permissions.includes(p),
      hasAnyPermission: (ps) => ps.some((p) => permissions.includes(p)),
      hasRole,
      isAdmin,
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider');
  return ctx;
};
