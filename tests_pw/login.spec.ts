import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

test('healed — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const button = page.locator('form.auth-form button[type="submit"]');
  await expect(button).toHaveCount(1);
  await expect(button).toHaveAccessibleName('Нэвтрэх');
  await button.click();
});

test(`семантик — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const button = page.getByRole('button', { name: 'Нэвтрэх', exact: true });
  await expect(button).toHaveCount(1);
  await button.click();
});
