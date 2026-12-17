import { useEffect, useState, type FormEvent } from 'react'
import { motion } from 'framer-motion'
import { Download, Smartphone } from 'lucide-react'
import { api, money } from '../api'
import type { Spec } from '../types'

const DEFAULT: Spec = { brand:'Samsung', ram:8, rom:256, battery:5000, display_inch:6.7, rear_camera:50, front_camera:12, processor_family:'Snapdragon' }

export default function PredictPage() {
  const [schema,setSchema]=useState<any>(null)
  const [spec,setSpec]=useState<Spec>(DEFAULT)
  const [result,setResult]=useState<any>(null)
  const [loading,setLoading]=useState(false)
  const [error,setError]=useState('')
  useEffect(()=>{api<any>('/api/features').then(setSchema).catch(e=>setError(e.message))},[])
  const update=(key:keyof Spec,value:string|number)=>setSpec(current=>({...current,[key]:typeof value==='number'?value:String(value)}))
  const submit=async(event:FormEvent)=>{
    event.preventDefault();setLoading(true);setError('')
    try{setResult(await api<any>('/api/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(spec)}))}
    catch(e){setError(e instanceof Error?e.message:'Prediction failed')}
    finally{setLoading(false)}
  }
  const download=()=>{
    if(!result)return
    const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}))
    const a=document.createElement('a');a.href=url;a.download='mobiprice-prediction.json';a.click();URL.revokeObjectURL(url)
  }
  return <div className="page-container">
    <div className="page-header"><span className="eyebrow">Price estimator</span><h1>Estimate a smartphone price</h1><p>Enter supported specifications to receive a real model prediction.</p></div>
    {error&&<div className="error-banner" role="alert">{error}</div>}
    <div className="prediction-layout">
      <form className="panel form-panel" onSubmit={submit}>
        <div className="panel-heading"><Smartphone/><div><h2>Specifications</h2><p>Hardware profile</p></div></div>
        <div className="form-grid">
          <label>Brand<select value={spec.brand} onChange={e=>update('brand',e.target.value)}>{schema?.brand?.map((v:string)=><option key={v}>{v}</option>)}</select></label>
          <label>Processor<select value={spec.processor_family} onChange={e=>update('processor_family',e.target.value)}>{schema?.processor_family?.map((v:string)=><option key={v}>{v}</option>)}</select></label>
          <label>RAM (GB)<input aria-label="RAM" type="number" min="2" max="64" value={spec.ram} onChange={e=>update('ram',Number(e.target.value))}/></label>
          <label>Storage (GB)<input aria-label="Storage" type="number" min="16" max="1024" value={spec.rom} onChange={e=>update('rom',Number(e.target.value))}/></label>
          <label>Battery (mAh)<input aria-label="Battery" type="number" min="1000" max="10000" value={spec.battery} onChange={e=>update('battery',Number(e.target.value))}/></label>
          <label>Display (inch)<input aria-label="Display" type="number" step="0.01" min="3" max="8" value={spec.display_inch} onChange={e=>update('display_inch',Number(e.target.value))}/></label>
          <label>Rear camera (MP)<input aria-label="Rear camera" type="number" min="0" max="300" value={spec.rear_camera} onChange={e=>update('rear_camera',Number(e.target.value))}/></label>
          <label>Front camera (MP)<input aria-label="Front camera" type="number" min="0" max="100" value={spec.front_camera} onChange={e=>update('front_camera',Number(e.target.value))}/></label>
        </div>
        <div className="form-actions"><button type="button" className="secondary" onClick={()=>setSpec(DEFAULT)}>Reset</button><button type="submit" className="primary" disabled={loading}>{loading?'Calculating...':'Predict Price'}</button></div>
      </form>
      <motion.div layout className="panel result-panel">
        {!result?<div className="empty-result"><div className="radar"><Smartphone/></div><h2>Ready for estimation</h2><p>Configure the specifications and submit the form.</p></div>:<motion.div initial={{opacity:0,y:12}} animate={{opacity:1,y:0}}>
          <div className="result-top"><span>Estimated market price</span><span className="segment">{result.price_segment}</span></div>
          <h2 className="predicted-price">{money(result.estimated_price)}</h2>
          <p className="range">Expected range: {money(result.price_low)} — {money(result.price_high)}</p>
          {result.warning&&<div className="warning">{result.warning}</div>}
          <div className="result-actions"><button className="secondary" onClick={download}><Download size={16}/>Download summary</button></div>
          <h3>Important factors</h3><div className="factor-list">{result.factors?.slice(0,5).map((factor:any)=><div key={factor.name}><span>{factor.name.replaceAll('_',' ')}</span><div className="progress"><i style={{width:`${Math.max(3,factor.importance*100)}%`}}/></div></div>)}</div>
        </motion.div>}
      </motion.div>
    </div>
  </div>
}
