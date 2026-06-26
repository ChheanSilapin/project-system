import { Client, ClientsListResponse, CreateClient, CreateResponse, UpdateClient } from '../schemas/Client';
import { apiRequest } from './axios';

export const clientApi = {
    getAllClients: async () => {
        const response = await apiRequest('/clients');
        return ClientsListResponse.parse(response);
    },
    createClient: async (data) => {
        const payload = CreateClient.parse(data);
        const response = await apiRequest('/clients/with_project', {
            method: 'POST',
            data: payload,
        });
        return CreateResponse.parse(response);
    },
    updateClient: async (id, data) => {
        const payload = UpdateClient.parse(data);
        const response = await apiRequest(`/clients/${id}`, {
            method: 'PATCH',
            data: payload,
        });
        return Client.parse(response);
    },
    getClientById: async (id) => {
        const response = await apiRequest(`/clients/${id}`);
        return Client.parse(response);
    }
}