import { useMutation, useQueryClient } from "@tanstack/react-query";
import { projectsApi } from "../../api/projectsApi";
import { toast } from "react-toastify";


export const useUpdateProjectMutation = (id) => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationKey: ["projects", id],
        mutationFn: (data) => projectsApi.update({ id, data }),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["projects"] });
            toast.success("Project updated successfully");
        },
        onError: (error) => {
            toast.error(error?.message || "Failed to update project");
        },
    });
};

export const useDeleteProjectMutation = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationKey: ["projects"],
        mutationFn: projectsApi.delete,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["projects"] });
            toast.success("Project deleted successfully");
        },
        onError: (error) => {
            toast.error(error?.message || "Failed to delete project");
        },
    });
};

