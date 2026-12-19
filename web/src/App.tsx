import { FormEvent, useCallback, useEffect, useMemo, useState } from 'react';

import { ApiError, createApiClient } from './api';
import type { ApplicationFormData, ApplicationRead, ApplicationStatus, UserRead } from './types';
import {
  APPLICATION_STATUSES,
  STATUS_LABELS,
  applicationToForm,
  buildDashboardSummary,
  emptyApplicationForm,
  formToPayload,
  formatDateTime,
} from './viewModel';

const TOKEN_STORAGE_KEY = 'cloud-job-tracker-token';
const API_URL_STORAGE_KEY = 'cloud-job-tracker-api-url';
const DEFAULT_API_URL = 'http://127.0.0.1:8080';
// Set at build time for the deployed site; then the API URL can't be changed in the UI.
const DEPLOYED_API_URL: string | undefined = import.meta.env.VITE_API_URL;

type AuthMode = 'login' | 'register';
type StatusFilter = ApplicationStatus | 'all';

function getInitialApiUrl(): string {
  if (DEPLOYED_API_URL) {
    return DEPLOYED_API_URL;
  }
  return localStorage.getItem(API_URL_STORAGE_KEY) ?? DEFAULT_API_URL;
}

function getInitialToken(): string {
  return localStorage.getItem(TOKEN_STORAGE_KEY) ?? '';
}

export default function App(): React.JSX.Element {
  const [apiUrl, setApiUrl] = useState<string>(getInitialApiUrl);
  const [token, setToken] = useState<string>(getInitialToken);
  const [authMode, setAuthMode] = useState<AuthMode>('login');
  const [email, setEmail] = useState<string>('demo@example.com');
  const [password, setPassword] = useState<string>('change-me-123');
  const [fullName, setFullName] = useState<string>('Demo User');
  const [user, setUser] = useState<UserRead | null>(null);
  const [applications, setApplications] = useState<ApplicationRead[]>([]);
  const [stats, setStats] = useState<ReturnType<typeof buildDashboardSummary>>(buildDashboardSummary(null));
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  const [form, setForm] = useState<ApplicationFormData>(emptyApplicationForm());
  const [editingId, setEditingId] = useState<string | null>(null);
  const [message, setMessage] = useState<string>('');
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);

  const api = useMemo(() => createApiClient(apiUrl), [apiUrl]);
  const isAuthenticated: boolean = token.trim() !== '';

  const setFriendlyError = useCallback((unknownError: unknown): void => {
    const errorMessage: string = unknownError instanceof ApiError || unknownError instanceof Error
      ? unknownError.message
      : 'Unexpected error';
    setError(errorMessage);
  }, []);

  const saveApiUrl = (value: string): void => {
    setApiUrl(value);
    localStorage.setItem(API_URL_STORAGE_KEY, value);
    setMessage('API URL saved.');
  };

  const refreshData = useCallback(async (): Promise<void> => {
    if (!isAuthenticated) {
      return;
    }

    setLoading(true);
    setError('');
    try {
      const [currentUser, applicationList, summary] = await Promise.all([
        api.me(token),
        api.listApplications(token, statusFilter),
        api.getStats(token),
      ]);
      setUser(currentUser);
      setApplications(applicationList);
      setStats(buildDashboardSummary(summary));
    } catch (unknownError: unknown) {
      setFriendlyError(unknownError);
      if (unknownError instanceof ApiError && unknownError.status === 401) {
        localStorage.removeItem(TOKEN_STORAGE_KEY);
        setToken('');
        setUser(null);
      }
    } finally {
      setLoading(false);
    }
  }, [api, isAuthenticated, setFriendlyError, statusFilter, token]);

  useEffect(() => {
    void refreshData();
  }, [refreshData]);

  const handleAuth = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
    event.preventDefault();
    setLoading(true);
    setError('');
    setMessage('');

    try {
      if (authMode === 'register') {
        await api.register({ email, password, full_name: fullName });
        setMessage('Account created. Logging in...');
      }

      const response = await api.login({ email, password });
      localStorage.setItem(TOKEN_STORAGE_KEY, response.access_token);
      setToken(response.access_token);
      setMessage(authMode === 'register' ? 'Registered and logged in.' : 'Logged in.');
    } catch (unknownError: unknown) {
      setFriendlyError(unknownError);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = (): void => {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken('');
    setUser(null);
    setApplications([]);
    setStats(buildDashboardSummary(null));
    setMessage('Logged out.');
  };

  const handleSaveApplication = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
    event.preventDefault();
    setLoading(true);
    setError('');
    setMessage('');

    try {
      if (editingId) {
        await api.updateApplication(token, editingId, formToPayload(form));
        setMessage('Application updated.');
      } else {
        await api.createApplication(token, formToPayload(form));
        setMessage('Application created.');
      }
      setForm(emptyApplicationForm());
      setEditingId(null);
      await refreshData();
    } catch (unknownError: unknown) {
      setFriendlyError(unknownError);
    } finally {
      setLoading(false);
    }
  };

  const startEdit = (application: ApplicationRead): void => {
    setEditingId(application.id);
    setForm(applicationToForm(application));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const cancelEdit = (): void => {
    setEditingId(null);
    setForm(emptyApplicationForm());
  };

  const deleteApplication = async (application: ApplicationRead): Promise<void> => {
    const confirmed: boolean = window.confirm(`Delete ${application.company} — ${application.position}?`);
    if (!confirmed) {
      return;
    }

    setLoading(true);
    setError('');
    try {
      await api.deleteApplication(token, application.id);
      setMessage('Application deleted.');
      await refreshData();
    } catch (unknownError: unknown) {
      setFriendlyError(unknownError);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="app-shell">
      <section className="hero-card">
        <div>
          <p className="eyebrow">Cloud Job Tracker</p>
          <h1>Simple job search dashboard</h1>
          <p className="hero-text">
            A small UI for the FastAPI backend: register, log in, track applications, filter statuses,
            and check progress without opening Swagger for every request.
          </p>
        </div>
        {!DEPLOYED_API_URL && (
          <div className="api-config-card">
            <label htmlFor="api-url">API URL</label>
            <div className="inline-form">
              <input
                id="api-url"
                value={apiUrl}
                onChange={(event) => setApiUrl(event.target.value)}
                placeholder="http://127.0.0.1:8080"
              />
              <button type="button" onClick={() => saveApiUrl(apiUrl)}>
                Save
              </button>
            </div>
            <p>Local Docker default: http://127.0.0.1:8080</p>
          </div>
        )}
      </section>

      {message && <div className="notice success">{message}</div>}
      {error && <div className="notice error">{error}</div>}

      {!isAuthenticated ? (
        <section className="panel auth-panel">
          <div className="panel-header">
            <div>
              <p className="eyebrow">Account</p>
              <h2>{authMode === 'login' ? 'Log in' : 'Create account'}</h2>
            </div>
            <button
              className="ghost-button"
              type="button"
              onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}
            >
              {authMode === 'login' ? 'Need account?' : 'Already have account?'}
            </button>
          </div>

          <form className="form-grid" onSubmit={handleAuth}>
            {authMode === 'register' && (
              <label>
                Full name
                <input value={fullName} onChange={(event) => setFullName(event.target.value)} required />
              </label>
            )}
            <label>
              Email
              <input type="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
            </label>
            <label>
              Password
              <input
                type="password"
                minLength={8}
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
              />
            </label>
            <button className="primary-button" type="submit" disabled={loading}>
              {loading ? 'Working...' : authMode === 'login' ? 'Log in' : 'Register + log in'}
            </button>
          </form>
        </section>
      ) : (
        <>
          <section className="toolbar">
            <div>
              <p className="eyebrow">Signed in</p>
              <h2>{user ? user.full_name : 'Loading user...'}</h2>
              <p>{user?.email}</p>
            </div>
            <div className="toolbar-actions">
              <button type="button" onClick={() => void refreshData()} disabled={loading}>
                Refresh
              </button>
              <button className="ghost-button" type="button" onClick={handleLogout}>
                Logout
              </button>
            </div>
          </section>

          <section className="stats-grid" aria-label="Application status summary">
            <article className="stat-card total-card">
              <span>Total</span>
              <strong>{stats.total}</strong>
            </article>
            {stats.cards.map((card) => (
              <article className="stat-card" key={card.status}>
                <span>{card.label}</span>
                <strong>{card.count}</strong>
              </article>
            ))}
          </section>

          <section className="content-grid">
            <form className="panel application-form" onSubmit={handleSaveApplication}>
              <div className="panel-header">
                <div>
                  <p className="eyebrow">Application</p>
                  <h2>{editingId ? 'Edit application' : 'Add application'}</h2>
                </div>
                {editingId && (
                  <button className="ghost-button" type="button" onClick={cancelEdit}>
                    Cancel edit
                  </button>
                )}
              </div>

              <label>
                Company
                <input
                  value={form.company}
                  onChange={(event) => setForm({ ...form, company: event.target.value })}
                  required
                />
              </label>
              <label>
                Position
                <input
                  value={form.position}
                  onChange={(event) => setForm({ ...form, position: event.target.value })}
                  required
                />
              </label>
              <label>
                Status
                <select
                  value={form.status}
                  onChange={(event) => setForm({ ...form, status: event.target.value as ApplicationStatus })}
                >
                  {APPLICATION_STATUSES.map((status) => (
                    <option key={status} value={status}>
                      {STATUS_LABELS[status]}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Applied at
                <input
                  type="datetime-local"
                  value={form.applied_at}
                  onChange={(event) => setForm({ ...form, applied_at: event.target.value })}
                />
              </label>
              <label className="full-width">
                Job URL
                <input
                  value={form.job_url}
                  onChange={(event) => setForm({ ...form, job_url: event.target.value })}
                  placeholder="https://company.example/jobs/backend"
                />
              </label>
              <label className="full-width">
                Notes
                <textarea
                  value={form.notes}
                  onChange={(event) => setForm({ ...form, notes: event.target.value })}
                  rows={4}
                  placeholder="Recruiter name, next step, interview notes..."
                />
              </label>
              <button className="primary-button full-width" type="submit" disabled={loading}>
                {editingId ? 'Save changes' : 'Create application'}
              </button>
            </form>

            <section className="panel list-panel">
              <div className="panel-header">
                <div>
                  <p className="eyebrow">Pipeline</p>
                  <h2>Applications</h2>
                </div>
                <label className="compact-label">
                  Filter
                  <select
                    value={statusFilter}
                    onChange={(event) => setStatusFilter(event.target.value as StatusFilter)}
                  >
                    <option value="all">All statuses</option>
                    {APPLICATION_STATUSES.map((status) => (
                      <option key={status} value={status}>
                        {STATUS_LABELS[status]}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              {applications.length === 0 ? (
                <div className="empty-state">
                  <strong>No applications yet.</strong>
                  <p>Add your first company on the left.</p>
                </div>
              ) : (
                <div className="application-list">
                  {applications.map((application) => (
                    <article className="application-card" key={application.id}>
                      <div className="application-main">
                        <span className={`status-pill status-${application.status}`}>
                          {STATUS_LABELS[application.status]}
                        </span>
                        <h3>{application.company}</h3>
                        <p>{application.position}</p>
                        <dl>
                          <div>
                            <dt>Applied</dt>
                            <dd>{formatDateTime(application.applied_at)}</dd>
                          </div>
                          <div>
                            <dt>Updated</dt>
                            <dd>{formatDateTime(application.updated_at)}</dd>
                          </div>
                        </dl>
                        {application.notes && <p className="notes">{application.notes}</p>}
                        {application.job_url && (
                          <a href={application.job_url} target="_blank" rel="noreferrer">
                            Open job post
                          </a>
                        )}
                      </div>
                      <div className="card-actions">
                        <button type="button" onClick={() => startEdit(application)}>
                          Edit
                        </button>
                        <button className="danger-button" type="button" onClick={() => void deleteApplication(application)}>
                          Delete
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </section>
          </section>
        </>
      )}
    </main>
  );
}
