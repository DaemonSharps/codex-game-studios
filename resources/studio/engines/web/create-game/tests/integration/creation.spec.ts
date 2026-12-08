import { expect, test } from '@playwright/test';
import { mkdirSync } from 'node:fs';

test('opens the game, responds to a player's key press, and saves a screenshot', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => { if (message.type() === 'error') errors.push(message.text()); });
  await page.goto('/');
  await expect(page.locator('#game-title')).toBeVisible();
  const position = page.locator('#status');
  await expect(position).toContainText('Beacon position: 320, 180');
  await page.keyboard.press('ArrowRight');
  await expect(position).toContainText('Beacon position: 332, 180');
  mkdirSync('evidence', { recursive: true });
  await page.screenshot({ path: 'evidence/initial-play.png' });
  expect(errors).toEqual([]);
});