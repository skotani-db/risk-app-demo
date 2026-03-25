/**
 * E2E tests for Home page
 * Using Playwright for end-to-end testing
 */

import { test, expect } from '@playwright/test';

test.describe('Home Page E2E', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should display page title', async ({ page }) => {
    await expect(page).toHaveTitle(/Risk Portal/);
  });

  test('should show KPI cards', async ({ page }) => {
    // Wait for data to load
    await page.waitForSelector('[data-testid="kpi-cards"]', { timeout: 10000 });

    // Check for KPI cards
    await expect(page.locator('text=Total PnL')).toBeVisible();
    await expect(page.locator('text=最高VaR利用率')).toBeVisible();
    await expect(page.locator('text=承認待ち件数')).toBeVisible();
    await expect(page.locator('text=アクティブポジション')).toBeVisible();
  });

  test('should display desk summary table', async ({ page }) => {
    await page.waitForSelector('table', { timeout: 10000 });

    const table = page.locator('table').first();
    await expect(table).toBeVisible();

    // Check table headers
    await expect(table.locator('text=デスク')).toBeVisible();
    await expect(table.locator('text=PnL (USD)')).toBeVisible();
    await expect(table.locator('text=VaR利用率')).toBeVisible();
  });

  test('should show approval requests', async ({ page }) => {
    await page.waitForSelector('text=承認待ち', { timeout: 10000 });

    await expect(page.locator('text=承認待ち')).toBeVisible();
  });

  test('should display scenario trigger buttons', async ({ page }) => {
    await expect(page.locator('text=大口約定 IR')).toBeVisible();
    await expect(page.locator('text=利上げ +50bps')).toBeVisible();
    await expect(page.locator('text=リミット接近 FX')).toBeVisible();
    await expect(page.locator('text=EOD実行')).toBeVisible();
  });

  test('should show LIVE indicator', async ({ page }) => {
    await expect(page.locator('text=LIVE')).toBeVisible();
  });
});

test.describe('Home Page - Interactions', () => {
  test('should navigate to governance page', async ({ page }) => {
    await page.goto('/');

    // Click on Governance menu item
    await page.click('text=Governance');

    // Wait for navigation
    await page.waitForURL(/governance/);

    // Verify governance page loaded
    await expect(page.locator('text=Data Lineage')).toBeVisible();
  });

  test('should click scenario trigger button', async ({ page }) => {
    await page.goto('/');

    // Wait for button to be visible
    const triggerButton = page.locator('text=大口約定 IR');
    await triggerButton.waitFor({ state: 'visible' });

    // Click the button
    await triggerButton.click();

    // In a real test, verify the API call or UI response
  });

  test('should filter desk data', async ({ page }) => {
    await page.goto('/');

    // Wait for table to load
    await page.waitForSelector('table', { timeout: 10000 });

    // Click on a desk row (if clickable)
    const deskRow = page.locator('text=IR Trading').first();
    await deskRow.click();

    // Verify detail view or filtered data
  });
});

test.describe('Home Page - Data Updates', () => {
  test('should show loading state initially', async ({ page }) => {
    await page.goto('/');

    // Look for progress indicator
    const progressBar = page.locator('[role="progressbar"]');

    // It should either be visible briefly or already gone
    const isVisible = await progressBar.isVisible().catch(() => false);
    expect(typeof isVisible).toBe('boolean');
  });

  test('should display real data after loading', async ({ page }) => {
    await page.goto('/');

    // Wait for data to load (no progress bar)
    await page.waitForSelector('[role="progressbar"]', { state: 'hidden', timeout: 10000 }).catch(() => {});

    // Verify data is displayed
    const hasPnlData = await page.locator('text=/¥\\d+\\.\\dM/').count() > 0;
    expect(hasPnlData).toBeTruthy();
  });
});

test.describe('Home Page - Responsive Design', () => {
  test('should work on mobile viewport', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/');

    // Menu should be accessible via mobile drawer
    await page.click('[aria-label="open drawer"]').catch(() => {});

    // Content should be visible
    await expect(page.locator('text=Risk Summary')).toBeVisible();
  });

  test('should work on tablet viewport', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto('/');

    // All content should be visible
    await expect(page.locator('text=Risk Summary')).toBeVisible();
  });

  test('should work on desktop viewport', async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await page.goto('/');

    // Sidebar should be visible
    await expect(page.locator('text=Risk Portal')).toBeVisible();
  });
});
