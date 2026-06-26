import { apiRequest } from "./axios";

export const rolesAPI = {
  getAll: (params = {}) => {
    const { page, limit, ...rest } = params || {};
    const offset = typeof page === "number" && typeof limit === "number" ? Math.max(0, (page - 1) * limit) : rest.offset;
    return apiRequest("/roles", { params: { limit, offset, ...rest } });
  },

  getById: (id) => apiRequest(`/roles/${id}`),

  create: (roleData) =>
    apiRequest("/roles", {
      method: "POST",
      data: roleData,
    }),

  update: (id, roleData) =>
    apiRequest(`/roles/${id}`, {
      method: "PATCH",
      data: roleData,
    }),

  delete: (id) =>
    apiRequest(`/roles/${id}`, {
      method: "DELETE",
    }),

  assignPermissions: (roleId, permissionIds) =>
    apiRequest(`/roles/${roleId}/permissions`, {
      method: "POST",
      data: { permission_ids: permissionIds },
    }),
  unassignPermission: (roleId, permissionId) =>
    apiRequest(`/roles/${roleId}/permissions/${permissionId}`, {
      method: "DELETE",
    }),

  getPermissions: (roleId) => apiRequest(`/roles/${roleId}/permissions`),

  getUsers: (roleId) => apiRequest(`/roles/${roleId}/users`),
};
