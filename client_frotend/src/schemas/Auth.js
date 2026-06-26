import { z } from 'zod';

const USERNAME_PATTERN = /^[a-zA-Z0-9_.-]+$/;

export const LoginSchema = z.object({
  user_name: z
    .string()
    .trim()
    .min(1, 'Username is required')
    .min(3, 'Username must be at least 3 characters')
    .regex(USERNAME_PATTERN, 'Username can only contain letters, numbers, dots, hyphens, and underscores'),
  password: z
    .string()
    .trim()
    .min(1, 'Password is required'),
});

export const LoginResponseSchema = z.object({
  access_token: z.string().min(1),
  token_type: z.string().optional().nullable(),
  expires_in: z.number().optional().nullable(),
  refresh_token: z.string().optional().nullable(),
  refresh_expires_in: z.number().optional().nullable(),
});
