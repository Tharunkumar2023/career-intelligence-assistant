import React, { useState } from 'react'
import axios from 'axios'
import './App.css'

type JobItem = {
  id: string
  name: string
  score?: number
  missing_skills?: string[]
  processing?: boolean
  error?: string
}

type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

export default function App() {
  const [resumeId, setResumeId] = useState<string | null>(null)
  const [resumePreview, setResumePreview] = useState<string>('')
  const [resumeName, setResumeName] = useState<string>('')
  const [jobs, setJobs] = useState<JobItem[]>([])
  const [status, setStatus] = useState<string>('')
  const [statusType, setStatusType] = useState<'info' | 'success' | 'error'>('info')
  const [uploading, setUploading] = useState(false)
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null)
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [chatInput, setChatInput] = useState('')
  const [chatLoading, setChatLoading] = useState(false)

  async function uploadFile(file: File) {
    const fd = new FormData()
    fd.append('file', file)
    const res = await axios.post('/api/upload/resume', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
    return res.data
  }

  async function handleResume(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files && e.target.files[0]
    if (!f) return
    setUploading(true)
    setStatus('Uploading resume...')
    setStatusType('info')
    try {
      const data = await uploadFile(f)
      setResumeId(data.id)
      setResumeName(f.name)
      setResumePreview(data.text_preview || '')
      setStatus('✓ Resume uploaded successfully')
      setStatusType('success')
    } catch (err) {
      console.error(err)
      setStatus('✗ Resume upload failed')
      setStatusType('error')
    } finally {
      setUploading(false)
    }
  }

  async function handleJobs(e: React.ChangeEvent<HTMLInputElement>) {
    const files = e.target.files
    if (!files || files.length === 0) return
    if (!resumeId) {
      setStatus('Please upload a resume first')
      setStatusType('error')
      return
    }
    
    setUploading(true)
    const newJobs: JobItem[] = []
    let hadError = false

    for (let i = 0; i < files.length; i++) {
      const f = files[i]
      setStatus(`Processing ${f.name}...`)
      setStatusType('info')
      try {
        const data = await uploadFile(f)
        const job: JobItem = { id: data.id, name: f.name, processing: true }
        newJobs.push(job)
        setJobs(prev => [...prev, job])

        // process chunks
        setStatus(`Analyzing ${f.name}...`)
        await axios.post(`/api/process/resume/${data.id}/chunks`)
        await axios.post(`/api/embeddings/${data.id}/index`)

        // compute match
        setStatus(`Computing match for ${f.name}...`)
        const matchRes = await axios.get('/api/analysis/match', { params: { resume_id: resumeId, job_id: data.id } })
        const score = matchRes.data.score_percent
        const missing = matchRes.data.missing_skills || []
        setJobs(prev => prev.map(j => j.id === data.id ? { ...j, score, missing_skills: missing, processing: false } : j))
      } catch (err) {
        hadError = true
        console.error(err)
        const errorMsg = axios.isAxiosError(err) ? err.response?.data?.detail || err.message : String(err)
        setJobs(prev => prev.map(j => j.id === newJobs[newJobs.length-1]?.id ? { ...j, processing: false, error: errorMsg } : j))
        setStatus(`✗ Failed processing ${f.name}`)
        setStatusType('error')
      }
    }

    setUploading(false)
    if (!hadError) {
      setStatus('✓ All jobs processed')
      setStatusType('success')
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return '#10b981'
    if (score >= 60) return '#f59e0b'
    return '#ef4444'
  }

  async function handleReset() {
    if (uploading) return
    setUploading(true)
    setStatus('Resetting workspace...')
    setStatusType('info')

    try {
      await axios.delete('/api/data/reset')
      setResumeId(null)
      setResumeName('')
      setResumePreview('')
      setJobs([])
      setSelectedJobId(null)
      setChatMessages([])
      setChatInput('')
      setStatus('✓ Workspace reset complete')
      setStatusType('success')
    } catch (err) {
      console.error(err)
      setStatus('✗ Failed to reset workspace')
      setStatusType('error')
    } finally {
      setUploading(false)
    }
  }

  async function handleChatSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!chatInput.trim() || !resumeId || !selectedJobId || chatLoading) return

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: chatInput,
      timestamp: new Date(),
    }
    setChatMessages(prev => [...prev, userMessage])
    setChatInput('')
    setChatLoading(true)

    try {
      const response = await axios.post('/api/chat', {
        resume_id: resumeId,
        job_id: selectedJobId,
        question: chatInput,
      })

      const answer = typeof response.data.answer === 'string'
        ? response.data.answer
        : JSON.stringify(response.data.answer)

      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: answer,
        timestamp: new Date(),
      }
      setChatMessages(prev => [...prev, assistantMessage])
      setStatus('✓ Chat response received')
      setStatusType('success')
    } catch (err) {
      console.error(err)
      const errorMsg = axios.isAxiosError(err) ? err.response?.data?.detail || err.message : String(err)
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `❌ Failed to get response: ${errorMsg}`,
        timestamp: new Date(),
      }
      setChatMessages(prev => [...prev, errorMessage])
      setStatus(`✗ Chat error: ${errorMsg}`)
      setStatusType('error')
    } finally {
      setChatLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <h1>🚀 Career Intelligence Assistant</h1>
          <p>Analyze your resume against job descriptions to identify skill gaps and alignment opportunities</p>
        </div>
      </header>

      <div className="container">
        {/* Status Bar */}
        {status && (
          <div className={`status status-${statusType}`}>
            {status}
          </div>
        )}

        <div className="main-grid">
          {/* Resume Section */}
          <section className="section resume-section">
            <div className="section-header">
              <h2>📄 Your Resume</h2>
              <span className="step-badge">Step 1</span>
            </div>
            
            <div className={`file-input-wrapper ${uploading ? 'disabled' : ''}`}>
              <input 
                type="file" 
                id="resume-input"
                accept=".pdf,.txt"
                onChange={handleResume}
                disabled={uploading}
                className="file-input"
              />
              <label htmlFor="resume-input" className="file-input-label">
                {resumeName ? `✓ ${resumeName}` : '📁 Click to upload or drag & drop'}
              </label>
            </div>

            {resumePreview && (
              <div className="preview">
                <h3>Preview</h3>
                <pre className="preview-content">{resumePreview}</pre>
              </div>
            )}
          </section>

          {/* Jobs Section */}
          <section className="section jobs-section">
            <div className="section-header">
              <h2>💼 Job Descriptions</h2>
              <span className="step-badge">Step 2</span>
            </div>
            
            <div className={`file-input-wrapper ${uploading || !resumeId ? 'disabled' : ''}`}>
              <input 
                type="file" 
                id="jobs-input"
                accept=".pdf,.txt"
                multiple
                onChange={handleJobs}
                disabled={uploading || !resumeId}
                className="file-input"
              />
              <label htmlFor="jobs-input" className="file-input-label">
                {!resumeId ? '⏳ Upload resume first' : '📁 Click to upload multiple files'}
              </label>
            </div>
          </section>
        </div>

        {/* Results Section */}
        {jobs.length > 0 && (
          <section className="section results-section">
            <h2>📊 Job Match Analysis</h2>
            <div className="jobs-grid">
              {jobs.map(j => (
                <div key={j.id} className="job-card">
                  <div className="job-header">
                    <h3>{j.name}</h3>
                    {j.processing && <span className="badge badge-processing">🔄 Processing</span>}
                    {j.error && <span className="badge badge-error">⚠ Error</span>}
                    {j.score !== undefined && !j.processing && <span className="badge badge-success">✓ Done</span>}
                  </div>

                  {j.score !== undefined && (
                    <div className="score-section">
                      <div className="score-label">
                        <span>Match Score</span>
                        <span className="score-value" style={{ color: getScoreColor(j.score) }}>
                          {j.score}%
                        </span>
                      </div>
                      <div className="progress-bar">
                        <div 
                          className="progress-fill"
                          style={{ width: `${j.score}%`, backgroundColor: getScoreColor(j.score) }}
                        />
                      </div>
                    </div>
                  )}

                  {j.missing_skills && j.missing_skills.length > 0 && (
                    <div className="skills-section">
                      <h4>🎯 Skills to Develop</h4>
                      <div className="skills-tags">
                        {j.missing_skills.map((skill, idx) => (
                          <span key={idx} className="skill-tag">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {j.error && (
                    <div className="error-message">
                      {j.error}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Chat Section */}
        {jobs.length > 0 && resumeId && (
          <section className="section chat-section">
            <div className="section-header">
              <h2>💬 Ask Questions</h2>
              <span className="step-badge">Step 3</span>
            </div>

            <div className="job-selector">
              <label>Select a job to analyze:</label>
              <select 
                value={selectedJobId || ''} 
                onChange={(e) => {
                  setSelectedJobId(e.target.value || null)
                  setChatMessages([])
                }}
                className="select-input"
              >
                <option value="">-- Choose a job --</option>
                {jobs.map(j => (
                  <option key={j.id} value={j.id}>
                    {j.name} {j.score !== undefined ? `(${j.score}%)` : ''}
                  </option>
                ))}
              </select>
            </div>

            {selectedJobId && (
              <>
                <div className="chat-container">
                  <div className="messages">
                    {chatMessages.length === 0 && (
                      <div className="empty-state">
                        <p>🤖 No messages yet. Ask a question about your resume and this job!</p>
                        <p className="hint">Try asking: "What skills am I missing?", "How does my experience align?", etc.</p>
                      </div>
                    )}
                    {chatMessages.map(msg => (
                      <div key={msg.id} className={`message message-${msg.role}`}>
                        <div className="message-content">
                          {msg.content}
                        </div>
                      </div>
                    ))}
                    {chatLoading && (
                      <div className="message message-assistant">
                        <div className="message-content loading">
                          <span>●</span><span>●</span><span>●</span>
                        </div>
                      </div>
                    )}
                  </div>

                  <form onSubmit={handleChatSubmit} className="chat-form">
                    <div className="input-wrapper">
                      <input
                        type="text"
                        value={chatInput}
                        onChange={(e) => setChatInput(e.target.value)}
                        placeholder="Ask a question about your fit for this role..."
                        disabled={chatLoading}
                        className="chat-input"
                      />
                      <button 
                        type="submit" 
                        disabled={!chatInput.trim() || chatLoading}
                        className="send-button"
                      >
                        {chatLoading ? '⏳' : '📤'}
                      </button>
                    </div>
                  </form>
                </div>
              </>
            )}
          </section>
        )}

        {/* Reset Section */}
        <section className="section reset-section">
          <div className="section-header">
            <h2>🧹 Reset Workspace</h2>
            <button className="reset-button" onClick={handleReset} disabled={uploading}>
              Reset All Data
            </button>
          </div>
          <p>Delete uploaded resumes, job descriptions, chunks, and embeddings to start fresh.</p>
        </section>
      </div>
    </div>
  )
}
