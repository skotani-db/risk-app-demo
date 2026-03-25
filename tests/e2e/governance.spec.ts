/**
 * E2E tests for Governance page - SHOWTIME feature
 * Tests Unity Catalog lineage, audit log, and time travel
 */

import { test, expect } from '@playwright/test';

test.describe('Governance Page E2E - SHOWTIME', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/governance');
  });

  test('should display governance page title', async ({ page }) => {
    await expect(page.locator('text=Governance [SHOWTIME]')).toBeVisible();
    await expect(page.locator('text=Unity Catalog の自動記録')).toBeVisible();
  });

  test('should show all governance tabs', async ({ page }) => {
    await expect(page.locator('text=Data Lineage')).toBeVisible();
    await expect(page.locator('text=Audit Log')).toBeVisible();
    await expect(page.locator('text=Time Travel')).toBeVisible();
    await expect(page.locator('text=Table History')).toBeVisible();
  });
});

test.describe('Data Lineage Tab', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/governance');
  });

  test('should display lineage data', async ({ page }) => {
    // Wait for lineage data to load
    await page.waitForSelector('text=Lakebase trading.trades', { timeout: 10000 });

    // Verify lineage chain
    await expect(page.locator('text=Lakebase trading.trades')).toBeVisible();
    await expect(page.locator('text=risk_demo.bronze.trades')).toBeVisible();
    await expect(page.locator('text=Lakehouse Sync CDC')).toBeVisible();
  });

  test('should show lineage flow arrows', async ({ page }) => {
    await page.waitForSelector('text=→', { timeout: 10000 });

    const arrows = await page.locator('text=→').count();
    expect(arrows).toBeGreaterThan(0);
  });

  test('should display success message', async ({ page }) => {
    await expect(
      page.locator('text=Unity Catalog が自動記録')
    ).toBeVisible();
  });
});

test.describe('Audit Log Tab', () => {
  test('should switch to audit log tab', async ({ page }) => {
    await page.goto('/governance');

    // Click Audit Log tab
    await page.click('text=Audit Log');

    // Wait for audit log content
    await page.waitForSelector('text=誰がいつ何を見たか', { timeout: 10000 });

    await expect(page.locator('text=誰がいつ何を見たか')).toBeVisible();
  });

  test('should display audit log table', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Audit Log');

    // Wait for table
    await page.waitForSelector('table', { timeout: 10000 });

    // Check table headers
    await expect(page.locator('text=User')).toBeVisible();
    await expect(page.locator('text=Action')).toBeVisible();
    await expect(page.locator('text=Table')).toBeVisible();
    await expect(page.locator('text=Time')).toBeVisible();
  });

  test('should show audit log records', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Audit Log');

    await page.waitForSelector('table', { timeout: 10000 });

    // Should have at least one audit record
    const rows = await page.locator('table tbody tr').count();
    expect(rows).toBeGreaterThan(0);
  });

  test('should display compliance message', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Audit Log');

    await expect(
      page.locator('text=コンプライアンス要件を追加実装ゼロで満たす')
    ).toBeVisible();
  });
});

test.describe('Time Travel Tab', () => {
  test('should switch to time travel tab', async ({ page }) => {
    await page.goto('/governance');

    // Click Time Travel tab
    await page.click('text=Time Travel');

    // Wait for time travel content
    await page.waitForSelector('text=過去時点のポジション再現', { timeout: 10000 });

    await expect(page.locator('text=過去時点のポジション再現')).toBeVisible();
  });

  test('should have timestamp input field', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Time Travel');

    // Check for timestamp input
    const timestampInput = page.locator('input[type="text"]').first();
    await expect(timestampInput).toBeVisible();

    // Verify default value
    const value = await timestampInput.inputValue();
    expect(value).toMatch(/\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}/);
  });

  test('should have execute button', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Time Travel');

    await expect(page.locator('text=再現 ▶')).toBeVisible();
  });

  test('should display SQL query example', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Time Travel');

    await expect(
      page.locator('text=SELECT * FROM risk_demo.gold.gold_pnl_by_desk')
    ).toBeVisible();

    await expect(
      page.locator('text=TIMESTAMP AS OF')
    ).toBeVisible();
  });

  test('should allow timestamp change', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Time Travel');

    const timestampInput = page.locator('input[type="text"]').first();

    // Clear and enter new timestamp
    await timestampInput.fill('2026-03-24 17:00:00');

    // Verify new value
    const value = await timestampInput.inputValue();
    expect(value).toBe('2026-03-24 17:00:00');
  });

  test('should click execute button', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Time Travel');

    // Click execute button
    const executeButton = page.locator('text=再現 ▶');
    await executeButton.click();

    // In real test, verify API call or results
  });
});

test.describe('Table History Tab', () => {
  test('should switch to table history tab', async ({ page }) => {
    await page.goto('/governance');

    // Click Table History tab
    await page.click('text=Table History');

    // Wait for history content
    await page.waitForSelector('text=Delta履歴', { timeout: 10000 });

    await expect(page.locator('text=Delta履歴')).toBeVisible();
  });

  test('should display history table', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Table History');

    await page.waitForSelector('table', { timeout: 10000 });

    // Check table headers
    await expect(page.locator('text=Version')).toBeVisible();
    await expect(page.locator('text=Timestamp')).toBeVisible();
    await expect(page.locator('text=Operation')).toBeVisible();
  });

  test('should show version numbers', async ({ page }) => {
    await page.goto('/governance');
    await page.click('text=Table History');

    await page.waitForSelector('table', { timeout: 10000 });

    // Should have version numbers like 42, 41, 40
    const hasVersions = await page.locator('text=/\\d+/').count() > 0;
    expect(hasVersions).toBeTruthy();
  });
});

test.describe('Governance - SHOWTIME Demo Flow', () => {
  test('should demonstrate complete governance workflow', async ({ page }) => {
    await page.goto('/governance');

    // Step 1: Show Data Lineage
    await expect(page.locator('text=Data Lineage')).toBeVisible();
    await page.waitForSelector('text=Lakebase trading.trades', { timeout: 10000 });

    // Step 2: Switch to Audit Log
    await page.click('text=Audit Log');
    await page.waitForSelector('text=誰がいつ何を見たか', { timeout: 10000 });

    // Step 3: Switch to Time Travel
    await page.click('text=Time Travel');
    await page.waitForSelector('text=過去時点のポジション再現', { timeout: 10000 });

    // Step 4: Execute time travel query
    await page.click('text=再現 ▶');

    // Verify all steps completed
    await expect(page.locator('text=Governance [SHOWTIME]')).toBeVisible();
  });

  test('should show all SHOWTIME messaging', async ({ page }) => {
    await page.goto('/governance');

    // Check for key demo messages
    await expect(
      page.locator('text=Unity Catalog の自動記録')
    ).toBeVisible();

    await expect(
      page.locator('text=ETLコードへの注釈不要')
    ).toBeVisible();
  });
});
