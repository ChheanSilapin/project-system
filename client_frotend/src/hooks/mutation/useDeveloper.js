import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "react-toastify";
import { developerApi } from "../../api/developerApi";

export const useDeveloperMutation = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationKey: ["developers"],
    mutationFn: developerApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["developers"] });
      toast.success("Developer created successfully");
    },
    onError: (error) => {
      toast.error(error?.message || "Failed to create developer");
    },
  });
};

export const useUpdateDeveloperMutation = (id) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationKey: ["developers", id],
    mutationFn: (data) => developerApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["developers"] });
      toast.success("Developer updated successfully");
    },
    onError: (error) => {
      toast.error(error?.message || "Failed to update developer");
    },
  });
};

export const useDeleteDeveloperMutation = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationKey: ["developers"],
    mutationFn: developerApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["developers"] });
      toast.success("Developer deleted successfully");
    },
    onError: (error) => {
      toast.error(error?.message || "Failed to delete developer");
    },
  });
};
