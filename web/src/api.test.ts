import { describe, expect, it, vi } from 'vitest';

import { ApiError, createApiClient } from './api';

describe('createApiClient', () => {
  it('normalizes base URLs and sends JSON login requests', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ access_token: 'token-123', token_type: 'bearer' }),
    });
    const client = createApiClient('http://127.0.0.1:8080/', fetchMock);

    const token = await client.login({ email: 'demo@example.com', password: 'change-me-123' });

    expect(token.access_token).toBe('token-123');
    expect(fetchMock).toHaveBeenCalledWith('http://127.0.0.1:8080/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: 'demo@example.com', password: 'change-me-123' }),
    });
  });

  it('sends bearer token for protected application list requests', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => [] });
    const client = createApiClient('http://api.example.test', fetchMock);

    await client.listApplications('token-123', 'applied');

    expect(fetchMock).toHaveBeenCalledWith('http://api.example.test/applications?status=applied', {
      headers: { Authorization: 'Bearer token-123' },
    });
  });

  it('raises ApiError with backend detail when requests fail', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: false,
      status: 401,
      json: async () => ({ detail: 'Invalid email or password' }),
    });
    const client = createApiClient('http://api.example.test', fetchMock);

    await expect(client.login({ email: 'bad@example.com', password: 'wrong' })).rejects.toMatchObject({
      status: 401,
      message: 'Invalid email or password',
    });
    expect(new ApiError(400, 'Bad request')).toBeInstanceOf(Error);
  });
});
