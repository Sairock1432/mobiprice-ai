// @vitest-environment jsdom
import { fireEvent, render, screen } from '@testing-library/react'
import '@testing-library/jest-dom/vitest'
import { expect, test, vi, beforeEach } from 'vitest'
import App from './App'

beforeEach(() => {
  localStorage.clear()
  vi.stubGlobal('scrollTo', vi.fn())
  vi.stubGlobal('fetch', vi.fn(async (input: string | URL | Request) => {
    const url = input instanceof Request ? input.url : String(input)
    let body: any = {}
    if (url.includes('/api/dataset/summary')) body = { raw_records:33600, cleaned_records:537, brands:21, average_price:26666, median_price:19999 }
    if (url.includes('/api/models/metrics')) body = { selected_model:'Random Forest', metrics:{r2:0.8751,mae:4384,rmse:6292,mape:17.57}, comparison:[] }
    if (url.includes('/api/features')) body = { brand:['Samsung','Oneplus'], ram:[8,12], rom:[128,256], processor_family:['Snapdragon','Dimensity'], battery:[5000], display_inch:[6.7], rear_camera:[50], front_camera:[12] }
    if (url.includes('/api/predictions/history')) body = { predictions:[{ id:1,brand:'Samsung',ram:8,rom:256,battery:5000,display_inch:6.7,predicted_price:27385,price_low:17266,price_high:37505,price_segment:'Mid',processor_family:'Snapdragon',timestamp:'2026-12-16T00:00:00Z' }] }
    if (url.includes('/api/analytics')) body = { brand_summary:[], price_distribution:[], ram_vs_price:[], storage_vs_price:[], battery_vs_price:[], camera_vs_price:[], segments:[], charm_pricing:[], rating_distribution:[] }
    if (url.includes('/api/models/feature-importance')) body = { features:[{feature:'numeric__ram',importance:.33}] }
    if (url.includes('/api/models/residuals')) body = { points:[], price_segments:[] }
    if (url.includes('/api/predict')) body = { estimated_price:27385,price_low:17266,price_high:37505,price_segment:'Mid',specifications:{brand:'Samsung',ram:8,rom:256,battery:5000,display_inch:6.7,rear_camera:50,front_camera:12,processor_family:'Snapdragon'},factors:[{name:'ram',importance:.33}],similar_smartphones:[],model_name:'Random Forest',model_version:'v1.0.0',timestamp:'2026-12-16T00:00:00Z' }
    if (url.includes('/api/compare')) body = { comparison:[{estimated_price:27385,price_low:17266,price_high:37505,price_segment:'Mid',specifications:{brand:'Samsung'}}] }
    return new Response(JSON.stringify(body), { status:200, headers:{'Content-Type':'application/json'} })
  }))
})

test('renders home and persistent theme navigation', async () => {
  render(<App />)
  expect(await screen.findByText(/Know Your/)).toBeInTheDocument()
  fireEvent.click(screen.getByRole('button',{name:'Toggle theme'}))
  expect(document.documentElement.dataset.theme).toBe('light')
  expect(localStorage.getItem('mobiprice-theme')).toBe('light')
})

test('navigates to all seven pages', async () => {
  render(<App />)
  const cases = [
    ['Predict','Estimate a smartphone price'],
    ['Analytics','Smartphone market analytics'],
    ['Compare','Smartphone comparison'],
    ['Model Insights','Model insights'],
    ['History','Prediction history'],
    ['About','MobiPrice AI'],
  ] as const
  for (const [label,heading] of cases) {
    fireEvent.click(screen.getAllByRole('button',{name:label})[0])
    expect(await screen.findByRole('heading',{name:heading})).toBeInTheDocument()
  }
})

test('prediction form submits and shows result', async () => {
  render(<App />)
  fireEvent.click(screen.getAllByRole('button',{name:'Predict'})[0])
  await screen.findByRole('heading',{name:'Estimate a smartphone price'})
  fireEvent.click(screen.getByRole('button',{name:'Predict Price'}))
  expect(await screen.findByText('Estimated market price')).toBeInTheDocument()
  expect(screen.getByText('₹27,385')).toBeInTheDocument()
})

test('prediction reset restores default values', async () => {
  render(<App />)
  fireEvent.click(screen.getAllByRole('button',{name:'Predict'})[0])
  await screen.findByRole('heading',{name:'Estimate a smartphone price'})
  fireEvent.change(screen.getByLabelText('RAM'),{target:{value:'16'}})
  expect(screen.getByLabelText('RAM')).toHaveValue(16)
  fireEvent.click(screen.getByRole('button',{name:'Reset'}))
  expect(screen.getByLabelText('RAM')).toHaveValue(8)
})

test('history search and sorting controls render', async () => {
  render(<App />)
  fireEvent.click(screen.getAllByRole('button',{name:'History'})[0])
  expect(await screen.findByRole('heading',{name:'Prediction history'})).toBeInTheDocument()
  const search=screen.getByPlaceholderText('Search brand')
  fireEvent.change(search,{target:{value:'Samsung'}})
  expect(search).toHaveValue('Samsung')
  fireEvent.change(screen.getByDisplayValue('Newest'),{target:{value:'highest'}})
})
