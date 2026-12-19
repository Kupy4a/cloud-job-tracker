import type {
  ApplicationFormData,
  ApplicationRead,
  ApplicationStatus,
  ApplicationWritePayload,
  DashboardSummary,
  StatsSummary,
} from './types';

export const APPLICATION_STATUSES: ApplicationStatus[] = [
  'saved',
  'applied',
  'screening',
  'technical_interview',
  'offer',
  'rejected',
  'archived',
];

export const STATUS_LABELS: Record<ApplicationStatus, string> = {
  saved: 'Saved',
  applied: 'Applied',
  screening: 'Screening',
  technical_interview: 'Technical interview',
  offer: 'Offer',
  rejected: 'Rejected',
  archived: 'Archived',
};

export function buildDashboardSummary(stats: StatsSummary | null): DashboardSummary {
  const total: number = stats?.total ?? 0;
  const cards = APPLICATION_STATUSES.map((status: ApplicationStatus) => ({
    status,
    label: STATUS_LABELS[status],
    count: stats?.[status] ?? 0,
  }));

  return { total, cards };
}

export function emptyApplicationForm(): ApplicationFormData {
  return {
    company: '',
    position: '',
    job_url: '',
    status: 'saved',
    applied_at: '',
    notes: '',
  };
}

export function applicationToForm(application: ApplicationRead): ApplicationFormData {
  return {
    company: application.company,
    position: application.position,
    job_url: application.job_url ?? '',
    status: application.status,
    applied_at: application.applied_at ? application.applied_at.slice(0, 16) : '',
    notes: application.notes ?? '',
  };
}

export function formToPayload(form: ApplicationFormData): ApplicationWritePayload {
  return {
    company: form.company.trim(),
    position: form.position.trim(),
    job_url: form.job_url.trim() === '' ? null : form.job_url.trim(),
    status: form.status,
    applied_at: form.applied_at === '' ? null : new Date(form.applied_at).toISOString(),
    notes: form.notes.trim() === '' ? null : form.notes.trim(),
  };
}

export function formatDateTime(value: string | null): string {
  if (!value) {
    return '—';
  }

  return new Intl.DateTimeFormat(undefined, {
    year: 'numeric',
    month: 'short',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value));
}
