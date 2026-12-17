import { useEffect,useState } from 'react'
import { Bar,BarChart,CartesianGrid,Legend,Scatter,ScatterChart,ResponsiveContainer,Tooltip,XAxis,YAxis } from 'recharts'
import { api,money } from '../api'
function Card({title,children}:{title:string,children:React.ReactNode}){return <article className="panel chart-card"><h2>{title}</h2><div className="chart-box">{children}</div></article>}
export default function InsightsPage(){
 const [metrics,setMetrics]=useState<any>(null);const [importance,setImportance]=useState<any>(null);const [residuals,setResiduals]=useState<any>(null)
 useEffect(()=>{api<any>('/api/models/metrics').then(setMetrics).catch(()=>undefined);api<any>('/api/models/feature-importance').then(setImportance).catch(()=>undefined);api<any>('/api/models/residuals').then(setResiduals).catch(()=>undefined)},[])
 return <div className="page-container"><div className="page-header"><span className="eyebrow">Model transparency</span><h1>Model insights</h1><p>Genuine held-out evaluation, feature importance and residual evidence.</p></div><div className="kpi-grid">{[['Selected model',metrics?.selected_model],['R²',metrics?.metrics?.r2?.toFixed(4)],['MAE',metrics?money(metrics.metrics.mae):'—'],['RMSE',metrics?money(metrics.metrics.rmse):'—'],['MAPE',metrics?`${metrics.metrics.mape.toFixed(2)}%`:'—']].map(([l,v])=><div className="kpi" key={l}><span>{l}</span><strong>{v||'—'}</strong></div>)}</div><div className="chart-grid">
 <Card title="Model comparison"><ResponsiveContainer><BarChart data={metrics?.comparison||[]} layout="vertical"><CartesianGrid strokeDasharray="3 3"/><XAxis type="number"/><YAxis type="category" dataKey="model" width={105}/><Tooltip/><Bar dataKey="r2" fill="#38BDF8"/></BarChart></ResponsiveContainer></Card>
 <Card title="Feature importance"><ResponsiveContainer><BarChart data={importance?.features?.slice(0,10)||[]} layout="vertical"><CartesianGrid strokeDasharray="3 3"/><XAxis type="number"/><YAxis type="category" dataKey="feature" width={130}/><Tooltip/><Bar dataKey="importance" fill="#818CF8"/></BarChart></ResponsiveContainer></Card>
 <Card title="Actual versus predicted"><ResponsiveContainer><ScatterChart><CartesianGrid/><XAxis type="number" dataKey="actual_price"/><YAxis type="number" dataKey="predicted_price"/><Tooltip/><Scatter data={residuals?.points?.slice(0,500)||[]} fill="#2DD4BF"/></ScatterChart></ResponsiveContainer></Card>
 <Card title="Segment performance"><ResponsiveContainer><BarChart data={residuals?.price_segments||[]}><CartesianGrid strokeDasharray="3 3"/><XAxis dataKey="price_segment"/><YAxis/><Tooltip/><Legend/><Bar dataKey="actual_mean" fill="#38BDF8"/><Bar dataKey="predicted_mean" fill="#818CF8"/></BarChart></ResponsiveContainer></Card>
 </div></div>
}
