import { useCallback,useEffect,useState } from 'react'
import { Download,History,Search,Smartphone,Trash2,X } from 'lucide-react'
import { API,api,money } from '../api'
export default function HistoryPage(){
 const [rows,setRows]=useState<any[]>([]);const [search,setSearch]=useState('');const [sort,setSort]=useState('newest');const [error,setError]=useState('');const [detail,setDetail]=useState<any>(null)
 const load=useCallback(()=>api<any>(`/api/predictions/history?search=${encodeURIComponent(search)}&sort=${sort}`)
   .then(d=>setRows(Array.isArray(d?.predictions)?d.predictions:[]))
   .catch(e=>{setRows([]);setError(e.message)}),[search,sort])
 useEffect(()=>{void load()},[load])
 const remove=async(id:number)=>{await api<any>(`/api/predictions/history/${id}`,{method:'DELETE'});void load()}
 const clear=async()=>{if(!window.confirm('Clear all prediction history?'))return;await api<any>('/api/predictions/history',{method:'DELETE'});void load()}
 return <div className="page-container"><div className="page-header"><span className="eyebrow">Saved estimates</span><h1>Prediction history</h1><p>Search, sort, review and export predictions stored in SQLite.</p></div>{error&&<div className="error-banner" role="alert">{error}</div>}<div className="history-toolbar"><label className="search-box"><Search size={17}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search brand"/></label><select value={sort} onChange={e=>setSort(e.target.value)}><option value="newest">Newest</option><option value="oldest">Oldest</option><option value="highest">Highest price</option><option value="lowest">Lowest price</option></select><button className="secondary" onClick={()=>window.open(`${API}/api/predictions/export`,'_blank')}><Download size={16}/>Export CSV</button><button className="danger" onClick={clear}><Trash2 size={16}/>Clear</button></div>
 <div className="history-list">{rows.length===0?<div className="empty-state"><History/><h2>No saved predictions</h2><p>Generate a prediction to start the history.</p></div>:rows.map(row=><article className="history-row" key={row.id} role="button" tabIndex={0} onClick={()=>setDetail(row)} onKeyDown={e=>e.key==='Enter'&&setDetail(row)}><div className="history-icon"><Smartphone/></div><div><h3>{row.brand} · {row.ram} GB RAM · {row.rom} GB</h3><p>{new Date(row.timestamp).toLocaleString()} · {row.processor_family}</p></div><div className="history-price"><strong>{money(row.predicted_price)}</strong><span>{row.price_segment}</span></div><button className="icon-button" onClick={e=>{e.stopPropagation();void remove(row.id)}} aria-label="Delete prediction"><Trash2 size={17}/></button></article>)}</div>
 {detail&&<div className="panel detail-modal" role="dialog" aria-modal="true" aria-label="Prediction details"><button className="icon-button" onClick={()=>setDetail(null)} aria-label="Close prediction details"><X/></button><h2>{detail.brand} prediction</h2><p>{detail.ram} GB RAM · {detail.rom} GB storage · {detail.battery} mAh</p><strong>{money(detail.predicted_price)}</strong><p>Range: {money(detail.price_low)} — {money(detail.price_high)}</p></div>}
 </div>
}
