import { z } from 'zod';


export const Client = z.object({
    id: z.number(),
    name: z.string(),
    email: z.email(),
    phone: z.string(),
    created_at: z.string(),
    project_names: z.array(z.string()).optional().nullable(),
});



export const CreateClient = z.object({
    name: z.string().min(1, "Name is required"),
    email: z.string().min(1, "Email is required").email("Invalid Email"),
    phone: z.string().min(1, "Phone is required"),
    description: z.string().optional().nullable(),
    project_name: z.string().min(1, "Project name is required"),
    project_description: z.string().optional().nullable(),
    status: z.enum(["planned", "active", "paused", "completed"]),
    components: z.array(
        z.object({
            key: z.string().min(1, "Project key name is required"),
            repo_url: z.url("Must be a valid URL"),
            app_url: z.url("Must be a valid URL"),
            start_at: z.string().min(1, "Start at is required"),
            completed_at: z.string().min(1, "Completed at is required"),
            server_url: z.url("Must be a valid URL"),
            developer_ids: z.array(z.number()).min(1, "Developer ids are required"),
        }).refine((data) => {
            if (!data.start_at || !data.completed_at) return true;
            return new Date(data.start_at) <= new Date(data.completed_at);
        }, {
            message: "Start date cannot be after completed date",
            path: ["start_at"]
        })
    ),
})
export const UpdateClient = z.object({
    name: z.string().optional().nullable(),
    email: z.email().optional().nullable(),
    phone: z.string().optional().nullable(),
    description: z.string().optional().nullable(),
})
export const CreateResponse = z.object({
    client_id: z.number(),
    project_id: z.number(),
    component_ids: z.array(z.number()),
    total_components: z.number(),
    total_members_assigned: z.number(),
    message: z.string(),
})

export const ClientsListResponse = z.array(Client);