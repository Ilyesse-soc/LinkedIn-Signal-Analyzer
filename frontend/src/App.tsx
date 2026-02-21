import { useMemo, useState } from 'react'

type AnalyzeRequest = {
  target_role: string
  input_type: 'text' | 'json'
  profile_text?: string
  profile_json?: unknown
  label?: string
}

type AnalyzeResponse = {
  id: string
  target_role: string
  extracted: {
    headline: string
    about: string
    experiences: Array<Record<string, unknown>>
    projects: Array<Record<string, unknown>>
    skills: string[]
  }
  keywords: {
    role: string[]
    tech: string[]
    missing: string[]
  }
  scores: {
    clarity: { score: number; breakdown: Record<string, unknown> }
    consistency: { score: number; breakdown: Record<string, unknown> }
    searchability: { score: number; breakdown: Record<string, unknown> }
    credibility: { score: number; breakdown: Record<string, unknown> }
  }
  recommendations: Array<{ title: string; reason: string; fix: string; example: string }>
  rewrites: { headline_variants: string[]; about_variant: string; experience_bullets: string[] }
}

const ROLE_OPTIONS = ['Data Engineer', 'Data Scientist', 'Machine Learning Engineer', 'Software Engineer', 'Product Manager']

function toMarkdown(r: AnalyzeResponse): string {
  const lines: string[] = []
  lines.push(`# LinkedIn Signal Analyzer Report`)
  lines.push(``) 
  lines.push(`**Analysis ID:** ${r.id}`)
  lines.push(`**Target role:** ${r.target_role}`)
  lines.push(``)
  lines.push(`## Scores`)
  lines.push(`- Clarity: ${r.scores.clarity.score}/100`)
  lines.push(`- Consistency: ${r.scores.consistency.score}/100`)
  lines.push(`- Searchability: ${r.scores.searchability.score}/100`)
  lines.push(`- Credibility: ${r.scores.credibility.score}/100`)
  lines.push(``)
  lines.push(`## Keywords`)
  lines.push(`- Role: ${r.keywords.role.join(', ') || '—'}`)
  lines.push(`- Tech: ${r.keywords.tech.join(', ') || '—'}`)
  lines.push(`- Missing: ${r.keywords.missing.join(', ') || '—'}`)
  lines.push(``)
  lines.push(`## Recommendations`)
  for (const rec of r.recommendations) {
    lines.push(`### ${rec.title}`)
    lines.push(rec.reason)
    lines.push(`**Fix:** ${rec.fix}`)
    lines.push(`**Example:** ${rec.example}`)
    lines.push(``)
  }
  lines.push(`## Rewrites`)
  lines.push(`### Headline variants`)
  for (const h of r.rewrites.headline_variants) lines.push(`- ${h}`)
  lines.push(``)
  lines.push(`### About`)
  lines.push(r.rewrites.about_variant)
  lines.push(``)
  lines.push(`### Experience bullets`)
  for (const b of r.rewrites.experience_bullets) lines.push(`- ${b}`)
  lines.push(``)
  return lines.join('\n')
}

function download(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

export default function App() {
  const apiBase = useMemo(() => import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000', [])

  const [targetRole, setTargetRole] = useState<string>('Data Engineer')
  const [label, setLabel] = useState<string>('')
  const [mode, setMode] = useState<'text' | 'json'>('text')
  const [profileText, setProfileText] = useState<string>('')
  const [profileJson, setProfileJson] = useState<string>('')

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string>('')
  const [result, setResult] = useState<AnalyzeResponse | null>(null)

  async function onUploadJson(file: File) {
    const text = await file.text()
    setProfileJson(text)
    setMode('json')
  }

  async function analyze() {
    setError('')
    setResult(null)
    setLoading(true)

    try {
      const payload: AnalyzeRequest = {
        target_role: targetRole,
        input_type: mode,
        label: label.trim() ? label.trim() : undefined,
      }

      if (mode === 'text') {
        payload.profile_text = profileText
      } else {
        payload.profile_json = profileJson ? JSON.parse(profileJson) : {}
      }

      const res = await fetch(`${apiBase}/api/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })

      if (!res.ok) {
        const t = await res.text()
        throw new Error(t || `HTTP ${res.status}`)
      }

      const data = (await res.json()) as AnalyzeResponse
      setResult(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Unexpected error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <header className="header">
        <h1>LinkedIn Signal Analyzer</h1>
        <p className="subtitle">Career Insights AI — analyses structurées, scores transparents, recommandations actionnables.</p>
      </header>

      <section className="card">
        <div className="grid">
          <div>
            <label>Target role</label>
            <select value={targetRole} onChange={(e) => setTargetRole(e.target.value)}>
              {ROLE_OPTIONS.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label>Label (optional)</label>
            <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder="e.g. client-2026-02" />
          </div>
          <div>
            <label>Input type</label>
            <select value={mode} onChange={(e) => setMode(e.target.value as 'text' | 'json')}>
              <option value="text">Paste text</option>
              <option value="json">JSON</option>
            </select>
          </div>
          <div>
            <label>Upload JSON</label>
            <input
              type="file"
              accept="application/json"
              onChange={(e) => {
                const f = e.target.files?.[0]
                if (f) void onUploadJson(f)
              }}
            />
          </div>
        </div>

        {mode === 'text' ? (
          <div className="block">
            <label>Profile text</label>
            <textarea
              value={profileText}
              onChange={(e) => setProfileText(e.target.value)}
              placeholder="Paste LinkedIn profile text here…"
              rows={12}
            />
          </div>
        ) : (
          <div className="block">
            <label>Profile JSON</label>
            <textarea
              value={profileJson}
              onChange={(e) => setProfileJson(e.target.value)}
              placeholder='{ "headline": "…", "about": "…", "experiences": [ ... ] }'
              rows={12}
            />
          </div>
        )}

        <div className="actions">
          <button onClick={() => void analyze()} disabled={loading}>
            {loading ? 'Analyzing…' : 'Analyze'}
          </button>
          {result ? (
            <>
              <button
                className="secondary"
                onClick={() => download(`analysis-${result.id}.json`, JSON.stringify(result, null, 2), 'application/json')}
              >
                Export JSON
              </button>
              <button className="secondary" onClick={() => download(`analysis-${result.id}.md`, toMarkdown(result), 'text/markdown')}>
                Export Markdown
              </button>
            </>
          ) : null}
        </div>

        {error ? <div className="error">{error}</div> : null}
      </section>

      {result ? (
        <section className="card">
          <h2>Results</h2>

          <div className="grid3">
            <div className="metric">
              <div className="k">Clarity</div>
              <div className="v">{result.scores.clarity.score}/100</div>
            </div>
            <div className="metric">
              <div className="k">Consistency</div>
              <div className="v">{result.scores.consistency.score}/100</div>
            </div>
            <div className="metric">
              <div className="k">Searchability</div>
              <div className="v">{result.scores.searchability.score}/100</div>
            </div>
            <div className="metric">
              <div className="k">Credibility</div>
              <div className="v">{result.scores.credibility.score}/100</div>
            </div>
          </div>

          <div className="block">
            <h3>Keywords</h3>
            <div className="chips">
              {(result.keywords.tech.length ? result.keywords.tech : ['—']).map((t) => (
                <span key={t} className="chip">{t}</span>
              ))}
            </div>
            {result.keywords.missing.length ? (
              <p className="hint">Missing: {result.keywords.missing.join(', ')}</p>
            ) : null}
          </div>

          <div className="block">
            <h3>Recommendations</h3>
            {result.recommendations.map((r) => (
              <div key={r.title} className="rec">
                <div className="recTitle">{r.title}</div>
                <div className="recBody">{r.reason}</div>
                <div className="recBody"><strong>Fix:</strong> {r.fix}</div>
                <div className="recBody"><strong>Example:</strong> {r.example}</div>
              </div>
            ))}
          </div>

          <div className="block">
            <h3>Rewrites</h3>
            <div className="rec">
              <div className="recTitle">Headline variants</div>
              <ul>
                {result.rewrites.headline_variants.map((h) => (
                  <li key={h}>{h}</li>
                ))}
              </ul>
            </div>
            <div className="rec">
              <div className="recTitle">About</div>
              <pre className="pre">{result.rewrites.about_variant}</pre>
            </div>
            <div className="rec">
              <div className="recTitle">Experience bullets</div>
              <ul>
                {result.rewrites.experience_bullets.map((b) => (
                  <li key={b}>{b}</li>
                ))}
              </ul>
            </div>
          </div>
        </section>
      ) : null}

      <footer className="footer">
        <span>API: {apiBase}</span>
      </footer>
    </div>
  )
}
