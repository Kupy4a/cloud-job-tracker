import { describe, expect, it } from 'vitest';

import { APPLICATION_STATUSES, buildDashboardSummary, emptyApplicationForm } from './viewModel';

describe('viewModel', () => {
  it('keeps every backend application status available for filters and forms', () => {
    expect(APPLICATION_STATUSES).toEqual([
      'saved',
      'applied',
      'screening',
      'technical_interview',
      'offer',
      'rejected',
      'archived',
    ]);
  });

  it('creates friendly dashboard counters from backend flat stats response', () => {
    const summary = buildDashboardSummary({
      total: 3,
      saved: 0,
      applied: 2,
      screening: 0,
      technical_interview: 0,
      offer: 0,
      rejected: 1,
      archived: 0,
    });

    expect(summary.total).toBe(3);
    expect(summary.cards.find((card) => card.status === 'applied')?.count).toBe(2);
    expect(summary.cards.find((card) => card.status === 'offer')?.count).toBe(0);
  });

  it('starts new application forms with backend-compatible defaults', () => {
    expect(emptyApplicationForm()).toEqual({
      company: '',
      position: '',
      job_url: '',
      status: 'saved',
      applied_at: '',
      notes: '',
    });
  });
});
