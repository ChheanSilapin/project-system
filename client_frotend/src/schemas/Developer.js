import { z } from 'zod';

export const DeveloperSchema = z.object({
  name: z.string().trim().min(1, 'Name is required'),
  position: z.string().trim().min(1, 'Position is required'),
  description: z.string().trim().optional(),
});
export const EditDeveloper = z.object({
  id: z.number(),
  name: z.string().optional(),
  position: z.string().optional(),
  description: z.string().optional(),
})
const DeveloperComponentAssignmentSchema = z.object({
  project_id: z.number(),
  project_name: z.string(),
  component_id: z.number(),
  component_key: z.string(),
});

export const DeveloperResponseSchema = z.object({
  id: z.number(),
  name: z.string(),
  position: z.string(),
  description: z.string().optional().nullable(),
  component_assignments: z.array(DeveloperComponentAssignmentSchema).optional().default([]),
  created_at: z.string(),
});

export const ListDevelopersResponse = z.array(DeveloperResponseSchema);

