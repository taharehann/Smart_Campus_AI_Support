import { describe, it, expect, vi, beforeEach } from 'vitest';
import { apiRequest, ApiError } from '../services/apiClient';

describe('apiClient service', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('sends X-User-Id header and parses JSON on success', async () => {
    const mockData = { status: 'ok', app: 'CampusAI' };
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => mockData,
    });

    const result = await apiRequest('/health', { userId: 'u_ali' });
    expect(result).toEqual(mockData);
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/health'),
      expect.objectContaining({
        headers: expect.objectContaining({
          'X-User-Id': 'u_ali',
        }),
      })
    );
  });

  it('throws ApiError with error details on non-200 response', async () => {
    const errorEnvelope = {
      error: {
        code: 'VALIDATION_ERROR',
        message: 'Invalid input',
        details: [{ field: 'origin', issue: 'Required' }],
      },
    };

    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 422,
      json: async () => errorEnvelope,
    });

    await expect(apiRequest('/requests', { method: 'POST', body: {} })).rejects.toThrow(ApiError);
  });
});

