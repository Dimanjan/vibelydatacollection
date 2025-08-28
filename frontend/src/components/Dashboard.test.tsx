import { render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Dashboard from './Dashboard';
import { describe, it, expect, beforeAll, afterAll, vi } from 'vitest';

// Mock fetch for the dataset
beforeAll(() => {
  (globalThis.fetch as any) = vi.fn(() =>
    Promise.resolve({
      ok: true,
      json: () => Promise.resolve({
        summary: {
          total_centers: 2,
          total_services: 10,
          total_packages: 5,
          total_images: 3,
          data_quality: {
            centers_with_services: 2,
            centers_with_images: 2,
            centers_with_logos: 2,
            centers_with_contact: 2,
            centers_with_pricing: 0,
          },
        },
        wellness_centers: [
          {
            id: 'center1',
            name: 'Test Center 1',
            type: 'spa',
            category: 'wellness',
            location: 'Kathmandu',
            url: '',
            contact_info: { phone: [], email: [], address: [] },
            services: ['Service 1'],
            packages: [],
            treatments: [],
            testimonials: [],
            pricing: [],
            images: [],
            logos: [],
            service_categories: {},
            pricing_insights: { price_range: { min: null, max: null, average: null }, price_categories: { budget: [], mid_range: [], premium: [], luxury: [] } },
            data_sources: [],
            last_updated: '',
          },
        ],
      }),
    }) as any
  );
});

afterAll(() => {
  (globalThis.fetch as any) = undefined;
});

describe('Dashboard', () => {
  it('renders stats and center cards', async () => {
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>
    );
    await waitFor(() => {
      const totalCentersCard = screen.getByText('Total Centers').closest('.card');
      expect(totalCentersCard).toBeInTheDocument();
      expect(within(totalCentersCard as HTMLElement).getByText('2')).toBeInTheDocument();
      expect(screen.getByText('Test Center 1')).toBeInTheDocument();
    });
  });
}); 