/**
 * Tests for Home page component
 */

import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import Home from '../../pages/Home';

// Mock fetch
global.fetch = jest.fn();

const mockSummaryData = {
  total_pnl: 45200000,
  max_var_utilization: 91,
  max_var_desk: 'FX Options',
  approval_count: 4,
  active_positions: 3241,
  last_updated: new Date().toISOString(),
  desks: [
    { desk: 'IR Trading', total_pnl_usd: 12300000, var_utilization_pct: 81, status: 'warning' },
    { desk: 'FX Options', total_pnl_usd: 8100000, var_utilization_pct: 91, status: 'alert' },
  ],
  approval_requests: [
    { request_id: 1, wf_type: 'LIMIT_CHANGE', title: 'FX Options VaR ¥20M→¥25M', requested_by: 'J.Tanaka' },
  ],
};

describe('Home Page', () => {
  beforeEach(() => {
    (fetch as jest.Mock).mockClear();
  });

  it('renders loading state initially', () => {
    (fetch as jest.Mock).mockImplementation(() => new Promise(() => {}));

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    expect(screen.getByRole('progressbar')).toBeInTheDocument();
  });

  it('renders summary data after loading', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Risk Summary')).toBeInTheDocument();
      expect(screen.getByText('¥45.2M')).toBeInTheDocument();
      expect(screen.getByText('91%')).toBeInTheDocument();
    });
  });

  it('renders desk summaries correctly', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('IR Trading')).toBeInTheDocument();
      expect(screen.getByText('FX Options')).toBeInTheDocument();
    });
  });

  it('displays approval requests', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/FX Options VaR/)).toBeInTheDocument();
      expect(screen.getByText('J.Tanaka')).toBeInTheDocument();
    });
  });

  it('shows scenario trigger buttons', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/大口約定/)).toBeInTheDocument();
      expect(screen.getByText(/利上げ/)).toBeInTheDocument();
      expect(screen.getByText(/リミット接近/)).toBeInTheDocument();
      expect(screen.getByText(/EOD実行/)).toBeInTheDocument();
    });
  });

  it('handles fetch error gracefully', async () => {
    (fetch as jest.Mock).mockRejectedValueOnce(new Error('API Error'));

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    // Should still render with fallback data
    await waitFor(() => {
      expect(screen.queryByRole('progressbar')).not.toBeInTheDocument();
    });
  });

  it('displays status indicators correctly', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      // Check for warning and alert status chips
      const statusChips = screen.getAllByText(/警告|注意/);
      expect(statusChips.length).toBeGreaterThan(0);
    });
  });
});

describe('Home Page - User Interactions', () => {
  it('approval buttons are clickable', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      const approveButtons = screen.getAllByText('承認');
      expect(approveButtons[0]).toBeEnabled();
    });
  });

  it('scenario trigger buttons are clickable', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      const triggerButton = screen.getByText(/大口約定/);
      expect(triggerButton).toBeEnabled();
      fireEvent.click(triggerButton);
      // Would need to mock the trigger API call to test fully
    });
  });
});

describe('Home Page - Data Formatting', () => {
  it('formats currency correctly', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      // Check that large numbers are formatted as millions
      expect(screen.getByText('¥45.2M')).toBeInTheDocument();
      expect(screen.getByText('¥12.3M')).toBeInTheDocument();
    });
  });

  it('displays percentages correctly', async () => {
    (fetch as jest.Mock).mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('91%')).toBeInTheDocument();
      expect(screen.getByText('81%')).toBeInTheDocument();
    });
  });
});
