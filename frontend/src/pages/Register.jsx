import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { register } from '../api'
import { useAuth } from '../hooks/useAuth'
import styles from './Auth.module.css'

const CITIES = ['delhi','mumbai','bengaluru','chennai','hyderabad','pune','ahmedabad','kolkata','other']
const TRANSPORTS = [
  { value: 'metro', label: '🚇 Metro' },
  { value: 'bus', label: '🚌 Bus' },
  { value: 'auto_cng', label: '🛺 Auto (CNG)' },
  { value: 'bike_petrol', label: '🏍️ Bike (Petrol)' },
  { value: 'car_petrol', label: '🚗 Car (Petrol)' },
  { value: 'car_diesel', label: '🚗 Car (Diesel)' },
  { value: 'car_cng', label: '🚗 Car (CNG)' },
  { value: 'cab_petrol', label: '🚕 Cab / Ola / Uber' },
  { value: 'wfh', label: '🏠 Work from Home' },
  { value: 'cycling', label: '🚲 Cycling' },
]
const DIETS = [
  { value: 'veg', label: '🥦 Vegetarian' },
  { value: 'eggetarian', label: '🥚 Eggetarian' },
  { value: 'nonveg_occasional', label: '🍗 Non-veg (3-4x/week)' },
  { value: 'nonveg_daily', label: '🥩 Non-veg (daily)' },
]
const ELECTRICITY = [
  { value: 'low', label: 'Low (under ₹500/month)' },
  { value: 'medium', label: 'Medium (₹500–1,500/month)' },
  { value: 'high', label: 'High (₹1,500–3,000/month)' },
  { value: 'very_high', label: 'Very High (₹3,000+/month)' },
]

export default function Register() {
  const [step, setStep] = useState(1)
  const [form, setForm] = useState({
    email: '', password: '', name: '', city: 'bengaluru',
    home_area: '', work_area: '', commute_distance_km: '',
    primary_transport: 'cab_petrol', diet_type: 'nonveg_occasional',
    electricity_range: 'medium', household_size: 1,
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { loginUser } = useAuth()
  const navigate = useNavigate()

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }))

  const handleSubmit = async () => {
    setLoading(true)
    setError('')
    try {
      const payload = {
        ...form,
        commute_distance_km: form.commute_distance_km ? parseFloat(form.commute_distance_km) : null,
        household_size: parseInt(form.household_size) || 1,
      }
      const res = await register(payload)
      loginUser(res.data.access_token, {
        id: res.data.user_id,
        name: res.data.name,
        has_profile: true,
      })
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed.')
      setStep(1)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.page}>
      <div className={styles.card} style={{ maxWidth: 480 }}>
        <div className={styles.brand}>
          <span className={styles.brandIcon}>🌿</span>
          <h1 className={styles.brandName}>HaritPath</h1>
        </div>

        <div className={styles.steps}>
          {[1, 2, 3].map((s) => (
            <div key={s} className={`${styles.stepDot} ${step >= s ? styles.stepActive : ''}`}>{s}</div>
          ))}
        </div>

        {step === 1 && (
          <div className={styles.form}>
            <p className={styles.stepTitle}>Create your account</p>
            <div>
              <label className="label">Your name</label>
              <input className="input" value={form.name} onChange={(e) => set('name', e.target.value)} placeholder="Rahul Sharma" />
            </div>
            <div>
              <label className="label">Email</label>
              <input className="input" type="email" value={form.email} onChange={(e) => set('email', e.target.value)} placeholder="you@example.com" />
            </div>
            <div>
              <label className="label">Password (min 8 characters)</label>
              <input className="input" type="password" value={form.password} onChange={(e) => set('password', e.target.value)} placeholder="••••••••" />
            </div>
            <button className="btn btn-primary" style={{ width: '100%', justifyContent: 'center' }}
              onClick={() => { if (form.name && form.email && form.password.length >= 8) setStep(2); else setError('Fill all fields. Password min 8 chars.') }}>
              Continue →
            </button>
          </div>
        )}

        {step === 2 && (
          <div className={styles.form}>
            <p className={styles.stepTitle}>Your commute</p>
            <div>
              <label className="label">City</label>
              <select className="input" value={form.city} onChange={(e) => set('city', e.target.value)}>
                {CITIES.map((c) => <option key={c} value={c}>{c.charAt(0).toUpperCase() + c.slice(1)}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Home area / neighbourhood</label>
              <input className="input" value={form.home_area} onChange={(e) => set('home_area', e.target.value)} placeholder="Koramangala, Bengaluru" />
            </div>
            <div>
              <label className="label">Work / school area</label>
              <input className="input" value={form.work_area} onChange={(e) => set('work_area', e.target.value)} placeholder="Whitefield, Bengaluru" />
            </div>
            <div>
              <label className="label">One-way commute distance (km)</label>
              <input className="input" type="number" min="0" value={form.commute_distance_km} onChange={(e) => set('commute_distance_km', e.target.value)} placeholder="15" />
            </div>
            <div>
              <label className="label">Primary way you commute</label>
              <select className="input" value={form.primary_transport} onChange={(e) => set('primary_transport', e.target.value)}>
                {TRANSPORTS.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
              </select>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button className="btn btn-secondary" onClick={() => setStep(1)}>← Back</button>
              <button className="btn btn-primary" style={{ flex: 1, justifyContent: 'center' }} onClick={() => setStep(3)}>Continue →</button>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className={styles.form}>
            <p className={styles.stepTitle}>Your lifestyle</p>
            <div>
              <label className="label">Diet type</label>
              <select className="input" value={form.diet_type} onChange={(e) => set('diet_type', e.target.value)}>
                {DIETS.map((d) => <option key={d.value} value={d.value}>{d.label}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Monthly electricity bill (approx)</label>
              <select className="input" value={form.electricity_range} onChange={(e) => set('electricity_range', e.target.value)}>
                {ELECTRICITY.map((e) => <option key={e.value} value={e.value}>{e.label}</option>)}
              </select>
            </div>
            <div>
              <label className="label">People in your household</label>
              <select className="input" value={form.household_size} onChange={(e) => set('household_size', e.target.value)}>
                {[1,2,3,4,5,6].map((n) => <option key={n} value={n}>{n} {n === 1 ? 'person' : 'people'}</option>)}
              </select>
            </div>
            {error && <p className="error-msg">{error}</p>}
            <div style={{ display: 'flex', gap: 8 }}>
              <button className="btn btn-secondary" onClick={() => setStep(2)}>← Back</button>
              <button className="btn btn-green" style={{ flex: 1, justifyContent: 'center' }} onClick={handleSubmit} disabled={loading}>
                {loading ? 'Setting up…' : '🌿 Start tracking'}
              </button>
            </div>
          </div>
        )}

        <p className={styles.switchLink}>
          Already have an account? <Link to="/login" className={styles.link}>Sign in</Link>
        </p>
      </div>
    </div>
  )
}
