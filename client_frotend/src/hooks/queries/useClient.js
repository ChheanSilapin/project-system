import { useQuery } from "@tanstack/react-query";
import { clientApi } from "../../api/clientApi";

export const useClientQuery = () => {
    return useQuery({
        queryKey: ['clients'],
        queryFn: clientApi.getAllClients,
        staleTime: 30 * 1000,
    });
}
export const useClientQueryById = (id) => {
    return useQuery({
        queryKey: ['clients', id],
        queryFn: () => clientApi.getClientById(id),
        staleTime: 30 * 1000,
        enabled: !!id,
    });
}