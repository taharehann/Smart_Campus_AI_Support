import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { apiRequest } from '../services/apiClient';
import AIInsights from '../pages/AIInsights';
import BookingScheduling from '../pages/BookingScheduling';
import EligibilityChecker from '../pages/EligibilityChecker';
import RequestHistory from '../pages/RequestHistory';
import SubmitRequest from '../pages/SubmitRequest';

vi.mock('../services/apiClient', () => ({ apiRequest: vi.fn() }));

describe('live data pages', () => {
  beforeEach(() => vi.resetAllMocks());

  it('renders live request history from the API', async () => {
    apiRequest.mockResolvedValueOnce([{
      request_id: 'req_live_1',
      request_type: 'Navigation_Only',
      status: 'completed',
      processing_ms: 3.2,
      summary: 'Route computed',
      pipeline_executed: ['search'],
    }]);

    render(<RequestHistory />);

    expect(await screen.findByText('req_live_1')).toBeInTheDocument();
    expect(screen.getByText('Route computed')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith('/requests?limit=200', { userId: 'u_ali' });
  });

  it('marks corrupt legacy latency values unavailable', async () => {
    apiRequest.mockResolvedValueOnce([{
      request_id: 'req_legacy_1',
      request_type: 'Navigation_Only',
      status: 'completed',
      processing_ms: 1_795_539_766_077.74,
      summary: 'Legacy route',
      pipeline_executed: ['search'],
    }]);

    render(<RequestHistory />);

    expect(await screen.findByText('req_legacy_1')).toBeInTheDocument();
    expect(screen.getByText('Unavailable')).toBeInTheDocument();
  });

  it('can show a route map for an urgent request with no pipeline route', async () => {
    const onOpenNavigationStudio = vi.fn();
    apiRequest
      .mockResolvedValueOnce({
        request_id: 'req_urgent_1',
        request_type: 'Urgent_Service_Request',
        status: 'triaged',
        summary: 'Urgent priority.',
        pipeline_executed: ['ann'],
        processing_ms: 2.4,
      })
      .mockResolvedValueOnce({
        route: {
          found: true,
          path: ['Hostel', 'Cafeteria', 'Library'],
          algorithm_used: 'A*',
          total_cost: 4,
          hops: 2,
          nodes_expanded: 3,
        },
      });

    render(<SubmitRequest selectedUserId="u_ali" setActiveTab={vi.fn()} onOpenNavigationStudio={onOpenNavigationStudio} />);
    fireEvent.click(screen.getByText('Urgent Service Request'));
    fireEvent.click(screen.getByRole('button', { name: 'Submit Request to FastAPI Backend' }));

    fireEvent.click(await screen.findByRole('button', { name: 'Calculate route & show 3D map' }));

    expect(await screen.findByRole('heading', { name: 'Campus 3D Spatial Twin' })).toBeInTheDocument();
    expect(apiRequest).toHaveBeenLastCalledWith('/navigation/route', {
      method: 'POST',
      body: { origin: 'Hostel', destination: 'Library', graph_mode: 'weighted' },
      userId: 'u_ali',
    });
    fireEvent.click(screen.getByRole('button', { name: 'Full Navigation Studio' }));
    expect(onOpenNavigationStudio).toHaveBeenCalledWith(expect.objectContaining({
      origin: 'Hostel',
      destination: 'Library',
      routeResult: expect.objectContaining({ path: ['Hostel', 'Cafeteria', 'Library'] }),
    }));
  });

  it('shows live ANN metrics and the backend confusion matrix', async () => {
    apiRequest.mockImplementation((path) => path === '/ann/metrics'
      ? Promise.resolve({
        metadata: { classes: ['Low', 'Normal', 'High', 'Urgent'], architecture: { mlp: { layer_sizes: [7, 4, 3, 4] } } },
        metrics: { test_comparison: {
          perceptron_baseline: { accuracy: 0.9467, f1_score: 0.7576, recall: 0.625 },
          mlp_multiclass: { accuracy: 0.8567, macro_f1: 0.854, weighted_f1: 0.856, confusion_matrix: [[36, 9, 0, 0], [6, 85, 14, 0], [0, 3, 99, 8], [0, 0, 3, 37]] },
        } },
      })
      : Promise.resolve({ total_requests: 1, average_processing_ms: 3.2, by_status: { completed: 1 } }));

    render(<AIInsights />);

    expect(await screen.findByText('85.67%')).toBeInTheDocument();
    expect(screen.getByText('0.8540')).toBeInTheDocument();
    expect(screen.getByText('99')).toBeInTheDocument();
    expect(screen.getByText('Total requests')).toBeInTheDocument();
  });

  it('loads active rules and submits a real eligibility query', async () => {
    apiRequest.mockImplementation((path) => {
      if (path === '/kb') return Promise.resolve({ facts: ['Student(Ali)'], rules: [{ id: 'R5', if: ['Instructor(x, c)'], then: 'MayBook(x, Lab1)' }] });
      return Promise.resolve({ validation: { allowed: true, entailed: true, goal: 'Eligible(Ali, AI)', explanation: 'Entailed by rule R3.', proof_trace: ['Fact found'], missing_premises: [] } });
    });

    render(<EligibilityChecker selectedUserId="u_ali" />);

    expect(await screen.findByText('MayBook(x, Lab1)')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Check eligibility' }));
    expect(await screen.findByText('Allowed by the knowledge base')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith('/eligibility/check', expect.objectContaining({ method: 'POST', userId: 'u_ali' }));
  });

  it('shows a solver assignment and current confirmed bookings', async () => {
    apiRequest.mockImplementation((path) => path === '/bookings'
      ? Promise.resolve([{ booking_id: 'book_1', resource_id: 'Lab1', slot: 'Mon-10', user_id: 'u_khan', attendees: 10 }])
      : Promise.resolve({ found: true, assignment: { G1: 'Slot1', G2: 'Slot2' }, constraints_checked: 19, backtracks: 2, heuristics_used: ['MRV', 'LCV'] }));

    render(<BookingScheduling />);

    expect(await screen.findByText('book_1')).toBeInTheDocument();
    expect(await screen.findByText('Slot1')).toBeInTheDocument();
    expect(screen.getByText('Slot2')).toBeInTheDocument();
    await waitFor(() => expect(apiRequest).toHaveBeenCalledWith('/csp/demo/exam-groups', { userId: 'u_ali' }));
  });
});
