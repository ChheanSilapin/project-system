import { apiRequest, setAuthToken } from "./axios";
import { LoginResponseSchema, LoginSchema } from "../schemas/Auth";

const getCurrentUser = async () => {
  const userResponse = await apiRequest("/auth/me");

  if (!userResponse) {
    throw new Error("Failed to retrieve authenticated user");
  }

  return userResponse;
};

export const authAPI = {
  login: async (credentials) => {
    setAuthToken(null);

    const payload = LoginSchema.parse(credentials);

    const tokenResponse = await apiRequest(
      "/auth/login",
      {
        method: "POST",
        data: payload,
      },
      false
    );

    const tokenData = LoginResponseSchema.parse(tokenResponse);

    setAuthToken(tokenData.access_token);
    return getCurrentUser();
  },

  getUser: getCurrentUser,

  changePassword: async (currentPassword, newPassword) => {
    const response = await apiRequest("/auth/change-password", {
      method: "POST",
      data: { current_password: currentPassword, new_password: newPassword },
    });
    return response;
  },

  logout: async () => {
    try {
      await apiRequest("/auth/logout", { method: "POST" });
    } catch (error) {
      console.warn("Logout endpoint failed:", error);
    } finally {
      setAuthToken(null);
    }
  },
};

