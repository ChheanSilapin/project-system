import { useQuery } from "@tanstack/react-query";
import { developerApi } from "../../api/developerApi";

export const useDeveloperQuery = () => {
  return useQuery({
    queryKey: ["developers"],
    queryFn: developerApi.getAll,
    staleTime: 30 * 1000,
  });
};

export const useDeveloperByIdQuery = (id) => {
  return useQuery({
    queryKey: ["developers", id],
    queryFn: () => developerApi.getById(id),
    staleTime: 30 * 1000,
    enabled: !!id,
  });
};
