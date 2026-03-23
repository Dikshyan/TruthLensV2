import React, { useState } from 'react';

// ── VERDICT CONFIG ────────────────────────────────────────────────────────────
const VERDICT_CONFIG = {
  Trustworthy:    { emoji: '✅', color: '#22c55e', bg: 'rgba(34,197,94,0.1)',  label: 'Trustworthy'    },
  Suspicious:     { emoji: '⚠️', color: '#f59e0b', bg: 'rgba(245,158,11,0.1)', label: 'Suspicious'     },
  Misinformation: { emoji: '❌', color: '#ef4444', bg: 'rgba(239,68,68,0.1)',  label: 'Misinformation' },
};

const CLAIM_CONFIG = {
  Supported:    { emoji: '✅', color: '#22c55e' },
  Contradicted: { emoji: '❌', color: '#ef4444' },
  Unverified:   { emoji: '❓', color: '#f59e0b' },
};

// ── SCORE BAR ─────────────────────────────────────────────────────────────────
function ScoreBar({ score, color }) {
  return (
    <div style={{ marginBottom: '12px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
        <span style={{ fontSize: '12px', color: '#94a3b8' }}>Credibility Score</span>
        <span style={{ fontSize: '14px', fontWeight: 700, color }}>{score}/100</span>
      </div>
      <div style={{ height: '6px', background: '#334155', borderRadius: '99px', overflow: 'hidden' }}>
        <div style={{
          height: '100%',
          width: `${score}%`,
          background: color,
          borderRadius: '99px',
          transition: 'width 0.8s ease',
        }} />
      </div>
    </div>
  );
}

// ── RESULT CARD ───────────────────────────────────────────────────────────────
function ResultCard({ result }) {
  const [showClaims, setShowClaims]           = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [showSources, setShowSources]         = useState(false);

  const config = VERDICT_CONFIG[result.verdict] || VERDICT_CONFIG['Suspicious'];

  return (
    <div style={{
      background: '#1e293b',
      border: `1px solid ${config.color}40`,
      borderRadius: '12px',
      padding: '16px',
      maxWidth: '320px',
      fontSize: '13px',
      color: '#e2e8f0',
    }}>

      {/* Verdict Badge */}
      <div style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '6px',
        background: config.bg,
        border: `1px solid ${config.color}`,
        borderRadius: '99px',
        padding: '4px 12px',
        marginBottom: '12px',
        fontWeight: 600,
        color: config.color,
        fontSize: '13px',
      }}>
        {config.emoji} {config.label}
      </div>

      {/* Score Bar */}
      <ScoreBar score={result.score} color={config.color} />

      {/* Explanation */}
      <p style={{ color: '#cbd5e1', lineHeight: '1.5', marginBottom: '12px' }}>
        {result.explanation}
      </p>

      {/* Keywords + Sentiment */}
      {result.keywords?.length > 0 && (
        <div style={{ marginBottom: '12px' }}>
          <div style={{ fontSize: '11px', color: '#64748b', marginBottom: '6px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Keywords
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
            {result.keywords.map((kw, i) => (
              <span key={i} style={{
                background: '#0f172a',
                border: '1px solid #334155',
                borderRadius: '6px',
                padding: '2px 8px',
                fontSize: '11px',
                color: '#94a3b8',
              }}>
                {kw}
              </span>
            ))}
            {result.sentiment && (
              <span style={{
                background: '#0f172a',
                border: '1px solid #334155',
                borderRadius: '6px',
                padding: '2px 8px',
                fontSize: '11px',
                color: result.sentiment === 'positive' ? '#22c55e' : result.sentiment === 'negative' ? '#ef4444' : '#94a3b8',
              }}>
                {result.sentiment}
              </span>
            )}
          </div>
        </div>
      )}

      {/* Claims — Collapsible */}
      {result.claims?.length > 0 && (
        <div style={{ marginBottom: '8px' }}>
          <button onClick={() => setShowClaims(!showClaims)} style={{
            background: 'none', border: 'none', color: '#94a3b8',
            cursor: 'pointer', fontSize: '12px', padding: '0',
            display: 'flex', alignItems: 'center', gap: '4px',
          }}>
            {showClaims ? '▾' : '▸'} Claims ({result.claims.length})
          </button>
          {showClaims && (
            <div style={{ marginTop: '8px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {result.claims.map((claim, i) => {
                const cc = CLAIM_CONFIG[claim.verdict] || CLAIM_CONFIG['Unverified'];
                return (
                  <div key={i} style={{
                    background: '#0f172a',
                    borderRadius: '8px',
                    padding: '8px 10px',
                    borderLeft: `3px solid ${cc.color}`,
                  }}>
                    <div style={{ fontWeight: 600, marginBottom: '2px' }}>
                      {cc.emoji} {claim.claim}
                    </div>
                    <div style={{ color: '#64748b', fontSize: '12px' }}>{claim.reasoning}</div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Suggestions — Collapsible */}
      {result.suggestions?.length > 0 && (
        <div style={{ marginBottom: '8px' }}>
          <button onClick={() => setShowSuggestions(!showSuggestions)} style={{
            background: 'none', border: 'none', color: '#94a3b8',
            cursor: 'pointer', fontSize: '12px', padding: '0',
            display: 'flex', alignItems: 'center', gap: '4px',
          }}>
            {showSuggestions ? '▾' : '▸'} How to verify
          </button>
          {showSuggestions && (
            <ol style={{ margin: '8px 0 0 16px', padding: 0, color: '#94a3b8', fontSize: '12px', lineHeight: '1.6' }}>
              {result.suggestions.map((s, i) => <li key={i}>{s}</li>)}
            </ol>
          )}
        </div>
      )}

      {/* Sources — Collapsible */}
      {result.sources?.length > 0 && (
        <div>
          <button onClick={() => setShowSources(!showSources)} style={{
            background: 'none', border: 'none', color: '#94a3b8',
            cursor: 'pointer', fontSize: '12px', padding: '0',
            display: 'flex', alignItems: 'center', gap: '4px',
          }}>
            {showSources ? '▾' : '▸'} Sources ({result.sources.length})
          </button>
          {showSources && (
            <div style={{ marginTop: '8px', display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {result.sources.map((src, i) => (
                <a key={i} href={src.link} target="_blank" rel="noreferrer" style={{
                  display: 'block',
                  background: '#0f172a',
                  borderRadius: '8px',
                  padding: '8px 10px',
                  textDecoration: 'none',
                  color: '#60a5fa',
                  fontSize: '12px',
                }}>
                  <div style={{ fontWeight: 600, marginBottom: '2px' }}>{src.title}</div>
                  <div style={{ color: '#475569', fontSize: '11px' }}>{src.snippet?.slice(0, 100)}...</div>
                </a>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ── MAIN CHAT MESSAGE ─────────────────────────────────────────────────────────
export default function ChatMessage({ message }) {
  const isUser = message.sender === 'user';

  return (
    <div style={{
      display: 'flex',
      justifyContent: isUser ? 'flex-end' : 'flex-start',
      marginBottom: '12px',
      alignItems: 'flex-start',
      gap: '8px',
    }}>
      {/* Bot Avatar */}
      {!isUser && (
        <div style={{
          width: '32px', height: '32px', borderRadius: '50%',
          background: '#6366f1', display: 'flex', alignItems: 'center',
          justifyContent: 'center', flexShrink: 0,
        }}>
          <span style={{ color: 'white', fontSize: '11px', fontWeight: 700 }}>TL</span>
        </div>
      )}

      {/* Message bubble or result card */}
      {message.type === 'result' ? (
        <ResultCard result={message.result} />
      ) : (
        <div style={{
          background: isUser ? '#6366f1' : '#334155',
          color: '#f1f5f9',
          padding: '10px 14px',
          borderRadius: isUser ? '18px 18px 4px 18px' : '18px 18px 18px 4px',
          maxWidth: '280px',
          fontSize: '13px',
          lineHeight: '1.5',
        }}>
          {message.text}
        </div>
      )}
    </div>
  );
}