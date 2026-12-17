import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, Legend, Pie, PieChart, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis } from 'recharts'
import { api, money } from '../api'

function Card({title,children}:{title:string,children:React.ReactNode}){return <article className="panel chart-card"><h2>{title}</h2><div className="chart-box">{children}</div></article>}
export default function AnalyticsPage(){
 const [summary,setSummary]=useState<any>(null);const [data,setData]=useState<any>(null);const [brand,setBrand]=useState('All');const [min,setMin]=useState(1000);const [max,setMax]=useState(175000);const [error,setError]=useState('')
 useEffect(()=>{api<any>('/api/dataset/summary').then(setSummary).catch(e=>setError(e.message))},[])
 useEffect(()=>{api<any>(`/api/analytics?brand=${encodeURIComponent(brand)}&price_min=${min}&price_max=${max}`).then((value)=>{setError('');setData(value)}).catch(e=>setError(e.message))},[brand,min,max])
 return <div className="page-container">
  <div className="page-header"><span className="eyebrow">Market intelligence</span><h1>Smartphone market analytics</h1><p>Actual market patterns derived from the audited dataset.</p></div>
  {error&&<div className="error-banner" role="alert">{error}</div>}
  <div className="kpi-grid">{[['Raw records',summary?.raw_records?.toLocaleString()],['Cleaned records',summary?.cleaned_records?.toLocaleString()],['Brands',summary?.brands],['Average price',summary?money(summary.average_price):'—'],['Median price',summary?money(summary.median_price):'—']].map(([l,v])=><div className="kpi" key={l}><span>{l}</span><strong>{v||'—'}</strong></div>)}</div>
  <div className="filter-bar"><label>Brand<select value={brand} onChange={e=>setBrand(e.target.value)}><option>All</option>{data?.brand_summary?.map((v:any)=><option key={v.brand}>{v.brand}</option>)}</select></label><label>Minimum price<input type="number" value={min} onChange={e=>setMin(Number(e.target.value))}/></label><label>Maximum price<input type="number" value={max} onChange={e=>setMax(Number(e.target.value))}/></label></div>
  <div className="chart-grid">
   <Card title="Price distribution"><ResponsiveContainer><BarChart data={data?.price_distribution||[]}><CartesianGrid strokeDasharray="3 3"/><XAxis dataKey="range" hide/><YAxis/><Tooltip/><Bar dataKey="count" fill="#38BDF8"/></BarChart></ResponsiveContainer></Card>
   <Card title="Brand median price"><ResponsiveContainer><BarChart data={data?.brand_summary?.slice(0,12)||[]} layout="vertical"><CartesianGrid strokeDasharray="3 3"/><XAxis type="number"/><YAxis type="category" dataKey="brand" width={72}/><Tooltip/><Bar dataKey="median" fill="#818CF8"/></BarChart></ResponsiveContainer></Card>
   <Card title="RAM versus price"><ResponsiveContainer><ScatterChart><CartesianGrid/><XAxis dataKey="ram"/><YAxis dataKey="price"/><Tooltip/><Scatter data={data?.ram_vs_price?.slice(0,500)||[]} fill="#2DD4BF"/></ScatterChart></ResponsiveContainer></Card>
   <Card title="Storage versus price"><ResponsiveContainer><ScatterChart><CartesianGrid/><XAxis dataKey="rom"/><YAxis dataKey="price"/><Tooltip/><Scatter data={data?.storage_vs_price?.slice(0,500)||[]} fill="#38BDF8"/></ScatterChart></ResponsiveContainer></Card>
   <Card title="Battery versus price"><ResponsiveContainer><ScatterChart><CartesianGrid/><XAxis dataKey="battery"/><YAxis dataKey="price"/><Tooltip/><Scatter data={data?.battery_vs_price?.slice(0,500)||[]} fill="#F59E0B"/></ScatterChart></ResponsiveContainer></Card>
   <Card title="Camera versus price"><ResponsiveContainer><ScatterChart><CartesianGrid/><XAxis dataKey="rear_camera"/><YAxis dataKey="price"/><Tooltip/><Scatter data={data?.camera_vs_price?.slice(0,500)||[]} fill="#2DD4BF"/></ScatterChart></ResponsiveContainer></Card>
   <Card title="Charm pricing"><ResponsiveContainer><PieChart><Tooltip/><Pie data={data?.charm_pricing||[]} dataKey="value" nameKey="name" innerRadius={58} outerRadius={82} fill="#38BDF8"/><Legend/></PieChart></ResponsiveContainer></Card>
   <Card title="Price segments"><ResponsiveContainer><BarChart data={data?.segments||[]}><CartesianGrid strokeDasharray="3 3"/><XAxis dataKey="segment"/><YAxis/><Tooltip/><Bar dataKey="count" fill="#818CF8"/></BarChart></ResponsiveContainer></Card>
  </div>
 </div>
}
