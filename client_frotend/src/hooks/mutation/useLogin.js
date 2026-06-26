import { useMutation } from "@tanstack/react-query";
import { authAPI } from "../../api/authApi";
import { useAuth } from "../../contexts/AuthContext";

export const useLoginMutation = () => {
  const { setAuthenticatedUser, clearAuthState } = useAuth();

  return useMutation({
    mutationKey: ['auth', 'login'],
    mutationFn: authAPI.login,
    onSuccess: (user) => {
      setAuthenticatedUser(user);
    },
    onError: () => {
      clearAuthState();
    },
  });
};

