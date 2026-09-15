import React, { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('careerpilot_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [token, setToken] = useState(() => {
    try {
      return localStorage.getItem('careerpilot_token') || null;
    } catch {
      return null;
    }
  });

  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let isMounted = true;
    const verifyUser = async () => {
      const savedToken = localStorage.getItem('careerpilot_token');
      if (!savedToken) {
        if (isMounted) setLoading(false);
        return;
      }

      try {
        const res = await authAPI.getMe();
        if (isMounted && res.data && res.data.success) {
          setUser(res.data.data);
          localStorage.setItem('careerpilot_user', JSON.stringify(res.data.data));
        }
      } catch (err) {
        // If token is invalid or backend unreachable, only clear if 401
        if (err.response && err.response.status === 401) {
          localStorage.removeItem('careerpilot_token');
          localStorage.removeItem('careerpilot_user');
          if (isMounted) {
            setUser(null);
            setToken(null);
          }
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    verifyUser();
    return () => {
      isMounted = false;
    };
  }, []);

  const login = async (email, password) => {
    const res = await authAPI.login({ email, password });
    if (res.data && res.data.success) {
      const { user: userData, token: jwtToken } = res.data.data;
      setUser(userData);
      setToken(jwtToken);
      localStorage.setItem('careerpilot_token', jwtToken);
      localStorage.setItem('careerpilot_user', JSON.stringify(userData));
      return userData;
    }
    throw new Error(res.data?.error?.message || 'Login failed');
  };

  const register = async (email, password, name) => {
    const res = await authAPI.register({
      name,
      email,
      password,
    });
    if (res.data && res.data.success) {
      const { user: userData, token: jwtToken } = res.data.data;
      setUser(userData);
      setToken(jwtToken);
      localStorage.setItem('careerpilot_token', jwtToken);
      localStorage.setItem('careerpilot_user', JSON.stringify(userData));
      return userData;
    }
    throw new Error(res.data?.error?.message || 'Registration failed');
  };

  const logout = async () => {
    try {
      await authAPI.logout();
    } catch (e) {
      // Ignore network errors on logout
    }
    localStorage.removeItem('careerpilot_token');
    localStorage.removeItem('careerpilot_user');
    setUser(null);
    setToken(null);
  };

  const updateCurrentUser = (updatedData) => {
    setUser((prev) => {
      const merged = { ...prev, ...updatedData };
      localStorage.setItem('careerpilot_user', JSON.stringify(merged));
      return merged;
    });
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!token && !!user,
        loading,
        login,
        register,
        logout,
        updateCurrentUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
