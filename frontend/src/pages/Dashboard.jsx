import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { getDashboard } from '../api'
import { useAuth } from '../hooks/useAuth'
import styles from './Dashboard.module.css'

function MetricCard({ label, value, sub, color }) {
  return (
    <div className={`${styles.metricCard} ${styles[`metric_${color}`]}`}>
      <span className={styles.metricLabel}>{label}</span>
      <span className={styles.metricValue}>{value}</span>
      {sub && <span className={styles.metricSub}>{sub}</span>}
    </div>
  )
}

function BudgetBar({ cat, data }) {
  const pct = Math.min(data.pct, 100)
  const over = data.pct > 100
  const warn = data.pct >= 80 && data.pct <= 100
  return (
    <div className={styles.budgetRow}>
      <div className={styles.budgetCat}>
        <span>{cat.charAt(0).toUpperCase() + cat.slice(1)}</span>
        <span className={styles.budgetAmt}>₹{data.spent.toFixed(0)} / ₹{data.limit.toFixed(0)}</span>
      </div>
      <div className={styles.budgetTrack}>
        <div
          className={`${styles.budgetFill} ${over ? styles.budgetOver : warn ? styles.budgetWarn : ''}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  )
}

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const { user } = useAuth()
  const navigate = useNavigate()

  useEffect(() => {
    getDashboard()
      .then((res) => setData(res.data))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className={styles.loading}><div className={styles.spinner} /></div>

  const recentChartData = data?.recent_logs?.slice(0, 7).reverse().map((log) => ({
    date: new Date(log.log_date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }),
    co2: parseFloat(log.total_co2_kg).toFixed(2),
    spend: parseFloat(log.total_spend_inr).toFixed(0),
  })) || []

  return (
    <div className="page-wide">
      <div className={styles.header}>
        <div>
          <h1 className={styles.greeting}>
            Good {new Date().getHours() < 12 ? 'morning' : new Date().getHours() < 17 ? 'afternoon' : 'evening'},
            {' '}{user?.name?.split(' ')[0] || 'there'} 👋
          </h1>
          <p className={styles.headerSub}>
            {new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}
          </p>
        </div>
        <button className="btn btn-primary" onClick={() => navigate('/log')}>
          ✏️ Log today
        </button>
      </div>

      <div className="grid4" style={{ marginBottom: '1.5rem' }}>
        <MetricCard label="Today spent" value={`₹${(data?.today_spend_inr || 0).toFixed(0)}`} color="blue" />
        <MetricCard label="Today CO₂" value={`${(data?.today_co2_kg || 0).toFixed(2)} kg`} color="green" />
        <MetricCard label="Month CO₂ saved" value={`${(data?.month_co2_saved_kg || 0).toFixed(1)} kg`} sub="vs your baseline" color="teal" />
        <MetricCard label="Possible monthly saving" value={`₹${(data?.potential_monthly_saving_inr || 0).toFixed(0)}`} sub="if you take the tip" color="amber" />
      </div>

      <div className={styles.mainGrid}>
        <div>
          {data?.top_tip && (
            <div className={styles.tipCard}>
              <span className={styles.tipIcon}>💡</span>
              <div>
                <p className={styles.tipTitle}>Today's tip</p>
                <p className={styles.tipText}>{data.top_tip}</p>
              </div>
            </div>
          )}

          {recentChartData.length > 0 && (
            <div className="card" style={{ marginTop: '1rem' }}>
              <p className="section-title">7-day CO₂ trend (kg)</p>
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={recentChartData} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
                  <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#6B87A4' }} />
                  <YAxis tick={{ fontSize: 11, fill: '#6B87A4' }} />
                  <Tooltip
                    contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #D0E4F5' }}
                    formatter={(v) => [`${v} kg CO₂`]}
                  />
                  <Bar dataKey="co2" radius={[4, 4, 0, 0]}>
                    {recentChartData.map((_, i) => (
                      <Cell key={i} fill={i === recentChartData.length - 1 ? '#378ADD' : '#97C459'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div>
          <div className="card" style={{ marginBottom: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <p className="section-title" style={{ margin: 0 }}>Monthly stats</p>
              <span className={styles.streak}>🔥 {data?.streak_days || 0} day streak</span>
            </div>
            <div className={styles.monthStats}>
              <div className={styles.monthStat}>
                <span className={styles.monthStatLabel}>Total spend</span>
                <span className={styles.monthStatVal} style={{ color: 'var(--color-blue-700)' }}>
                  ₹{(data?.month_spend_inr || 0).toFixed(0)}
                </span>
              </div>
              <div className={styles.monthStat}>
                <span className={styles.monthStatLabel}>Total CO₂</span>
                <span className={styles.monthStatVal} style={{ color: 'var(--color-green-700)' }}>
                  {(data?.month_co2_kg || 0).toFixed(1)} kg
                </span>
              </div>
            </div>
          </div>

          {Object.keys(data?.budget_usage || {}).length > 0 && (
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <p className="section-title" style={{ margin: 0 }}>Budget usage</p>
                <button className={styles.setBudgetLink} onClick={() => navigate('/budget')}>
                  Edit →
                </button>
              </div>
              {Object.entries(data.budget_usage).map(([cat, bdata]) => (
                <BudgetBar key={cat} cat={cat} data={bdata} />
              ))}
            </div>
          )}

          {Object.keys(data?.budget_usage || {}).length === 0 && (
            <div className={styles.noBudget}>
              <p>No budget set for this month.</p>
              <button className="btn btn-secondary" onClick={() => navigate('/budget')} style={{ marginTop: 8 }}>
                Set budget →
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
