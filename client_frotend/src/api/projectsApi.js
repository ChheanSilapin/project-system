import { apiRequest } from "./axios";
import { ProjectResposeSchema, ProjectsListResponses, UpdateProject } from "../schemas/Project";

export const projectsApi = {
    getAll: async () => {
        const response = await apiRequest("/projects");
        return ProjectsListResponses.parse(response);
    },

    getById: async (id) => {
        const response = await apiRequest(`/projects/${id}`);
        return ProjectResposeSchema.parse(response);
    },

    update: async ({ id, data }) => {
        const payload = UpdateProject.parse(data);
        const response = await apiRequest(`/projects/${id}`, {
            method: "PATCH",
            data: payload,
        });
        return ProjectResposeSchema.parse(response);
    },
    delete: async (id) => {
        await apiRequest(`/projects/${id}`, {
            method: "DELETE",
        });
    },
};