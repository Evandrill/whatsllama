import { z } from 'zod';

export const SettingsSchema = z.object({
  isActive: z.boolean().optional(),
  modelName: z.string().optional(),
  systemPrompt: z.string().optional(),
  relaunchActive: z.boolean().optional(),
  relaunchHours: z.number().min(0.01).optional(),
  relaunchPrompt: z.string().optional(),
});

export const QueryPayloadSchema = z.object({
  question: z.string().min(1),
  chat_history: z.array(z.object({
    role: z.enum(['user', 'assistant']),
    content: z.string()
  })).optional()
});
