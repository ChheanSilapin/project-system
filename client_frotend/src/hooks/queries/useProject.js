import { useQuery } from "@tanstack/react-query";
import { projectsApi } from "../../api/projectsApi";

export const useProjectsQuery = () => {
  return useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.getAll,
    staleTime: 30 * 1000,
  });
};

export const useProjectQueryById = (id) => {
  return useQuery({
    queryKey: ["projects", id],
    queryFn: () => projectsApi.getById(id),
    staleTime: 30 * 1000,
    enabled: !!id,
  });
};