import { useState, useRef, useEffect } from 'react'
import { submitLog } from '../../api'
import styles from './ChatBox.module.css'

const PLACEHOLDER_HINTS = [
  'e.g. "took Ola 12km to office, had chicken biryani ₹160, AC on 6 hours"',
  'e.g. "metro to work, veg lunch at canteen ₹80, bought earphones ₹800"',
  'e.g. "bike to office 8km, mutton curry for dinner, electricity bill ₹1400"',
]

export default function ChatBox({ onLogSubmitted, selectedDate }) {
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [placeholder] = useState(
    PLACEHOLDER_HINTS[Math.floor(Math.random() * PLACEHOLDER_HINTS.length)]
  )
  const textareaRef = useRef(null)

  useEffect(() => {
    if (textareaRef.current) textareaRef.current.focus()
  }, [])

  const handleSubmit = async () => {
    const msg = message.trim()
    if (!msg) return
    setLoading(true)
    setError('')
    try {
      const res = await submitLog(msg, selectedDate)
      setMessage('')
      if (onLogSubmitted) onLogSubmitted(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Something went wrong. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) handleSubmit()
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <span className={styles.headerIcon}>✏️</span>
        <div>
          <p className={styles.headerTitle}>What did you do today?</p>
          <p className={styles.headerSub}>Type naturally — transport, food, energy, shopping</p>
        </div>
      </div>

      <div className={styles.inputArea}>
        <textarea
          ref={textareaRef}
          className={styles.textarea}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          rows={4}
          disabled={loading}
        />
        <div className={styles.inputFooter}>
          <span className={styles.hint}>Ctrl + Enter to submit</span>
          <button
            className={`btn btn-primary ${styles.submitBtn}`}
            onClick={handleSubmit}
            disabled={loading || !message.trim()}
          >
            {loading ? (
              <span className={styles.spinner} />
            ) : (
              <>
                <span>Analyse</span>
                <span>→</span>
              </>
            )}
          </button>
        </div>
      </div>

      {error && <p className="error-msg" style={{ marginTop: '10px' }}>{error}</p>}

      <div className={styles.examples}>
        <p className={styles.exampleLabel}>Quick examples:</p>
        <div className={styles.exampleChips}>
          {[
            'took Ola 10km, chicken lunch ₹150',
            'metro to work, veg meals today',
            'bike 6km, electricity bill ₹1200',
            'WFH today, dal rice meals, AC 4hrs',
          ].map((ex) => (
            <button
              key={ex}
              className={styles.chip}
              onClick={() => setMessage(ex)}
            >
              {ex}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
