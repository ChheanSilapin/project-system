import { z } from 'zod';

const Components = z.object({
  id: z.number(),
  key: z.string(),
  repo_url: z.string(),
  app_url: z.string(),
  server_url: z.string(),
});
export const ProjectResposeSchema = z.object({
  id: z.number(),
  client_id: z.number(),
  project_name: z.string(),
  description: z.string(),
  start_at: z.string(),
  completed_at: z.string().optional().nullable(),
  status: z.string(),
  created_at: z.string(),
  components: z.array(Components).optional().default([]),
});



export const UpdateProject = z.object({
  project_name: z.string().optional().nullable(),
  description: z.string().optional().nullable(),
  start_at: z.string().optional().nullable(),
  completed_at: z.string().optional().nullable(),
  status: z.enum(["planned", "active", "paused", "completed"]),
})

export const ProjectsListResponses = z.array(ProjectResposeSchema);