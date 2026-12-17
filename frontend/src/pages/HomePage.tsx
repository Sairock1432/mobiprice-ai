import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { BarChart3, BrainCircuit, ChevronRight, History } from 'lucide-react'
import { api, money } from '../api'

export default function HomePage({ navigate }: { navigate: (page: string) => void }) {
  const [summary, setSummary] = useState<any>(null)
  const [metrics, setMetrics] = useState<any>(null)
  useEffect(() => {
    api<any>('/api/dataset/summary').then(setSummary).catch(() => undefined)
    api<any>('/api/models/metrics').then(setMetrics).catch(() => undefined)
  }, [])
  return (
    <div>
      <section className="hero-section">
        <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} className="hero-copy">
          <span className="eyebrow"><BrainCircuit size={15} /> Intelligent market estimation</span>
          <h1>Know Your<br /><em>Smartphone&apos;s Worth.</em></h1>
          <p>Estimate realistic smartphone prices from hardware specifications using a trained, evidence-based machine learning model.</p>
          <div className="hero-actions">
            <button className="primary" onClick={() => navigate('predict')}>Predict Your Mobile Price <ChevronRight size={17} /></button>
            <button className="secondary" onClick={() => navigate('analytics')}>Explore Market Analytics</button>
          </div>
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.96 }} animate={{ opacity: 1, scale: 1 }} className="phone-stage">
          <div className="phone-glow" />
          <div className="phone">
            <div className="phone-speaker" />
            <div className="phone-screen">
              <span className="phone-label">Estimated value</span>
              <strong>{summary ? money(summary.median_price) : 'Loading...'}</strong>
              <div className="phone-chart">{[45,62,54,78,68,92,82].map((height, index) => <i key={index} style={{ height: `${height}%` }} />)}</div>
            </div>
          </div>
          <div className="metric-float float-one"><span>Brands</span><strong>{summary?.brands ?? '—'}</strong></div>
          <div className="metric-float float-two"><span>Model R²</span><strong>{metrics?.metrics?.r2?.toFixed(3) ?? '—'}</strong></div>
        </motion.div>
      </section>
      <section className="stat-strip">
        {[
          ['Raw records', summary?.raw_records?.toLocaleString() ?? '—'],
          ['Cleaned listings', summary?.cleaned_records?.toLocaleString() ?? '—'],
          ['Brands', summary?.brands ?? '—'],
          ['Median price', summary ? money(summary.median_price) : '—'],
        ].map(([label, value]) => <div key={label}><span>{label}</span><strong>{value}</strong></div>)}
      </section>
      <section className="section">
        <div className="section-heading"><span>Model intelligence</span><h2>One model. Market-level context.</h2></div>
        <div className="feature-grid">
          <article className="feature-card"><BrainCircuit /><h3>Real ML predictions</h3><p>A trained Random Forest pipeline estimates price from hardware specifications.</p></article>
          <article className="feature-card"><BarChart3 /><h3>Live market analytics</h3><p>Every chart and KPI is generated from the audited smartphone dataset.</p></article>
          <article className="feature-card"><History /><h3>Persistent history</h3><p>Predictions are saved locally in SQLite and remain available after restart.</p></article>
        </div>
      </section>
    </div>
  )
}
