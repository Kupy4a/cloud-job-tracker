import type {
  ApplicationRead,
  ApplicationStatus,
  ApplicationWritePayload,
  LoginRequest,
  RegisterRequest,
  StatsSummary,
  TokenResponse,
  UserRead,
} from './types';

export type FetchFn = (input: string, init?: RequestInit) => Promise<Response>;

interface BackendErrorBody {
  detail?: string;
}

export class ApiError extends Error {
  public readonly status: number;

  public constructor(status: number, message: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

export interface ApiClient {
  health: () => Promise<{ status: string }>;
  register: (payload: RegisterRequest) => Promise<UserRead>;
  login: (payload: LoginRequest) => Promise<TokenResponse>;
  me: (token: string) => Promise<UserRead>;
  listApplications: (token: string, status?: ApplicationStatus | 'all') => Promise<ApplicationRead[]>;
  createApplication: (token: string, payload: ApplicationWritePayload) => Promise<ApplicationRead>;
  updateApplication: (token: string, id: string, payload: ApplicationWritePayload) => Promise<ApplicationRead>;
  deleteApplication: (token: string, id: string) => Promise<void>;
  getStats: (token: string) => Promise<StatsSummary>;
}

function normalizeBaseUrl(baseUrl: string): string {
  return baseUrl.trim().replace(/\/+$/, '');
}

async function parseJson<T>(response: Response): Promise<T> {
  return (await response.json()) as T;
}

async function request<T>(fetchFn: FetchFn, url: string, init?: RequestInit): Promise<T> {
  const response: Response = await fetchFn(url, init);

  if (!response.ok) {
    let message: string = `Request failed with status ${response.status}`;
    try {
      const body: BackendErrorBody = await parseJson<BackendErrorBody>(response);
      if (body.detail) {
        message = body.detail;
      }
    } catch {
      // Keep the generic status-based message when the backend returns no JSON body.
    }
    throw new ApiError(response.status, message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return parseJson<T>(response);
}

function jsonHeaders(token?: string): HeadersInit {
  return token
    ? { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` }
    : { 'Content-Type': 'application/json' };
}

function authHeaders(token: string): HeadersInit {
  return { Authorization: `Bearer ${token}` };
}

export function createApiClient(baseUrl: string, fetchFn: FetchFn = fetch): ApiClient {
  const root: string = normalizeBaseUrl(baseUrl);

  return {
    health: async (): Promise<{ status: string }> => request(fetchFn, `${root}/health`),

    register: async (payload: RegisterRequest): Promise<UserRead> =>
      request(fetchFn, `${root}/auth/register`, {
        method: 'POST',
        headers: jsonHeaders(),
        body: JSON.stringify(payload),
      }),

    login: async (payload: LoginRequest): Promise<TokenResponse> =>
      request(fetchFn, `${root}/auth/login`, {
        method: 'POST',
        headers: jsonHeaders(),
        body: JSON.stringify(payload),
      }),

    me: async (token: string): Promise<UserRead> =>
      request(fetchFn, `${root}/users/me`, {
        headers: authHeaders(token),
      }),

    listApplications: async (token: string, status?: ApplicationStatus | 'all'): Promise<ApplicationRead[]> => {
      const query: string = status && status !== 'all' ? `?status=${encodeURIComponent(status)}` : '';
      return request(fetchFn, `${root}/applications${query}`, {
        headers: authHeaders(token),
      });
    },

    createApplication: async (token: string, payload: ApplicationWritePayload): Promise<ApplicationRead> =>
      request(fetchFn, `${root}/applications`, {
        method: 'POST',
        headers: jsonHeaders(token),
        body: JSON.stringify(payload),
      }),

    updateApplication: async (token: string, id: string, payload: ApplicationWritePayload): Promise<ApplicationRead> =>
      request(fetchFn, `${root}/applications/${encodeURIComponent(id)}`, {
        method: 'PATCH',
        headers: jsonHeaders(token),
        body: JSON.stringify(payload),
      }),

    deleteApplication: async (token: string, id: string): Promise<void> =>
      request<void>(fetchFn, `${root}/applications/${encodeURIComponent(id)}`, {
        method: 'DELETE',
        headers: authHeaders(token),
      }),

    getStats: async (token: string): Promise<StatsSummary> =>
      request(fetchFn, `${root}/stats/summary`, {
        headers: authHeaders(token),
      }),
  };
}
