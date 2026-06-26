import { apiRequest } from "./axios";
import { DeveloperResponseSchema, DeveloperSchema, EditDeveloper, ListDevelopersResponse } from "../schemas/Developer";

export const developerApi = {
  getAll: async () => {
    const response = await apiRequest("/developers");
    return ListDevelopersResponse.parse(response);
  },
  getById: async (id) => {
    const response = await apiRequest(`/developers/${id}`);
    return DeveloperResponseSchema.parse(response);
  },
  create: async (data) => {
    const payload = DeveloperSchema.parse(data);
    const response = await apiRequest("/developers", {
      method: "POST",
      data: payload,
    });
    return DeveloperResponseSchema.parse(response);
  },
  update: async (id, data) => {
    const payload = EditDeveloper.parse(data);
    const response = await apiRequest(`/developers/${id}`, {
      method: "PATCH",
      data: payload,
    });
    return DeveloperResponseSchema.parse(response);
  },
  delete: async (id) => {
    await apiRequest(`/developers/${id}`, {
      method: "DELETE",
    });
  },

};
