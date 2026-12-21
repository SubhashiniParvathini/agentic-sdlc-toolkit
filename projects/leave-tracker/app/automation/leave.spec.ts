import { test, expect } from '@playwright/test';

const baseURL = process.env.LEAVE_BASE_URL ?? 'http://127.0.0.1:8001';

test('a valid request starts as pending', async ({ request }) => {
  const created = await request.post(`${baseURL}/requests`, {
    data: {
      employee_name: `Playwright ${Date.now()}`,
      leave_type: 'annual',
      start_date: '2026-07-01',
      end_date: '2026-07-02',
      reason: 'Automation source'
    }
  });
  expect(created.status()).toBe(201);
  expect((await created.json()).status).toBe('pending');
});

test('an end date before the start date is rejected', async ({ request }) => {
  const response = await request.post(`${baseURL}/requests`, {
    data: {
      employee_name: 'Date check',
      leave_type: 'sick',
      start_date: '2026-07-05',
      end_date: '2026-07-01'
    }
  });
  expect(response.status()).toBe(422);
});

test('only a pending request can be approved and then stays listed', async ({ request }) => {
  const created = await request.post(`${baseURL}/requests`, {
    data: {
      employee_name: `Decide ${Date.now()}`,
      leave_type: 'unpaid',
      start_date: '2026-08-01',
      end_date: '2026-08-01'
    }
  });
  const leave = await created.json();
  const approved = await request.post(`${baseURL}/requests/${leave.id}/approve`);
  expect(approved.status()).toBe(200);
  expect((await approved.json()).status).toBe('approved');
  const again = await request.post(`${baseURL}/requests/${leave.id}/reject`);
  expect(again.status()).toBe(409);
  const removed = await request.delete(`${baseURL}/requests/${leave.id}`);
  expect(removed.status()).toBe(409);
});
