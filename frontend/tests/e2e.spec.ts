import { test, expect } from '@playwright/test'

const screenshot = async (page: any, name: string) => {
  await page.screenshot({ path: `../docs/screenshots/${name}.png`, fullPage: true })
}

test('complete application workflow', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.goto('/')
  await expect(page.getByText('Know Your')).toBeVisible()
  await screenshot(page, '01-home-desktop')

  await page.getByRole('button', { name: 'Predict', exact: true }).click()
  await expect(page.getByText('Estimate a smartphone price')).toBeVisible()
  await screenshot(page, '02-prediction-form')

  await page.getByRole('button', { name: 'Predict Price' }).click()
  await expect(page.getByText('Estimated market price')).toBeVisible()
  await screenshot(page, '03-prediction-result')

  await page.getByRole('button', { name: 'History', exact: true }).click()
  await expect(page.getByText('Prediction history')).toBeVisible()
  await screenshot(page, '04-history')

  await page.getByRole('button', { name: 'Compare', exact: true }).click()
  await expect(page.getByText('Smartphone comparison')).toBeVisible()
  await page.getByRole('button', { name: 'Compare estimates' }).click()
  await expect(page.getByText('Configuration 1')).toBeVisible()
  await screenshot(page, '05-comparison')

  await page.getByRole('button', { name: 'Analytics', exact: true }).click()
  await expect(page.getByText('Smartphone market analytics')).toBeVisible()
  await screenshot(page, '06-analytics')

  await page.getByRole('button', { name: 'Model Insights', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Model insights' })).toBeVisible()
  await screenshot(page, '07-model-insights')

  await page.setViewportSize({ width: 390, height: 844 })
  await page.getByRole('button', { name: 'Open menu' }).click()
  await page.getByRole('button', { name: 'Home', exact: true }).click()
  await screenshot(page, '08-mobile-home')

  await page.getByRole('button', { name: 'Toggle theme' }).click()
  await screenshot(page, '09-light-mode')
})

test('responsive viewports and dark/light themes', async ({ page }) => {
  await page.goto('/')

  await page.setViewportSize({ width: 1280, height: 720 })
  await screenshot(page, '10-laptop-home-dark')

  await page.setViewportSize({ width: 768, height: 1024 })
  await screenshot(page, '11-tablet-home-dark')

  await page.getByRole('button', { name: 'Toggle theme' }).click()
  await screenshot(page, '12-tablet-home-light')

  await page.setViewportSize({ width: 390, height: 844 })
  await page.getByRole('button', { name: 'Open menu' }).click()
  await page.getByRole('button', { name: 'Predict', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Estimate a smartphone price' })).toBeVisible()
  await screenshot(page, '13-mobile-predict-light')
})
