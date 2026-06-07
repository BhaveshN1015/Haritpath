import { useState } from 'react'
import ChatBox from '../components/chat/ChatBox'
import LogResult from '../components/chat/LogResult'
import styles from './LogToday.module.css'

export default function LogToday() {
  const [result, setResult] = useState(null)
  const today = new Date().toISOString().split('T')[0]

  return (
    <div className="page">
      <div className={styles.header}>
        <h1 className={styles.title}>Log Your Day</h1>
        <p className={styles.sub}>
          Tell us what you did — transport, food, energy, shopping. We'll calculate your CO₂ and money impact.
        </p>
      </div>

      <ChatBox
        onLogSubmitted={setResult}
        selectedDate={today}
      />

      {result && <LogResult log={result} />}

      {!result && (
        <div className={styles.howItWorks}>
          <p className="section-title">How it works</p>
          <div className={styles.steps}>
            <div className={styles.step}>
              <span className={styles.stepNum}>1</span>
              <div>
                <p className={styles.stepTitle}>Type your day naturally</p>
                <p className={styles.stepDesc}>No forms. Just write what you did — transport mode, food, electricity bill, shopping. Mix everything in one message.</p>
              </div>
            </div>
            <div className={styles.step}>
              <span className={styles.stepNum}>2</span>
              <div>
                <p className={styles.stepTitle}>AI extracts and calculates</p>
                <p className={styles.stepDesc}>Our AI uses India-specific data (CEA grid factor, city transport costs) to calculate both rupee cost and CO₂ for each activity.</p>
              </div>
            </div>
            <div className={styles.step}>
              <span className={styles.stepNum}>3</span>
              <div>
                <p className={styles.stepTitle}>Get one specific money-saving tip</p>
                <p className={styles.stepDesc}>Based on your biggest expense+emission, you get one actionable swap with the exact monthly saving in ₹.</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
