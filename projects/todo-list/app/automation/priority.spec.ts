import { test, expect } from '@playwright/test';

const baseURL = process.env.API_BASE_URL ?? 'http://127.0.0.1:8000';

test('new task defaults to medium priority', async ({ request }) => {
  const created = await request.post(`${baseURL}/tasks`, {
    data: { title: `Playwright task ${Date.now()}` }
  });
  expect(created.status()).toBe(201);
  expect((await created.json()).priority).toBe('medium');
});

test('priority can be updated to high', async ({ request }) => {
  const created = await request.post(`${baseURL}/tasks`, { data: { title: `Priority ${Date.now()}` } });
  const task = await created.json();
  const updated = await request.patch(`${baseURL}/tasks/${task.id}/priority`, { data: { priority: 'high' } });
  expect(updated.status()).toBe(200);
  expect((await updated.json()).priority).toBe('high');
});

test('unsupported priority is rejected', async ({ request }) => {
  const created = await request.post(`${baseURL}/tasks`, { data: { title: `Invalid ${Date.now()}` } });
  const task = await created.json();
  const response = await request.patch(`${baseURL}/tasks/${task.id}/priority`, { data: { priority: 'urgent' } });
  expect(response.status()).toBe(422);
});
