import { useMutation, useQueryClient } from "@tanstack/react-query";
import { clientApi } from "../../api/clientApi";
import { toast } from "react-toastify";

export const useClientMutation = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationKey: ["clients"],
        mutationFn: clientApi.createClient,
        onSuccess: async () => {
            await Promise.all([
                queryClient.invalidateQueries({ queryKey: ["clients"] }),
                queryClient.invalidateQueries({ queryKey: ["projects"] }),
            ]);
            toast.success("Client created successfully");
        },
        onError: (error) => {
            toast.error(error?.message || "Failed to create client");
        },
    });
}

export const useUpdateClientMutation = (id) => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationKey: ["clients", id],
        mutationFn: (data) => clientApi.updateClient(id, data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["clients"] });
            toast.success("Client updated successfully");
        },
        onError: (error) => {
            toast.error(error?.message || "Failed to update client");
        },
    });
}   