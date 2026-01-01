'use client'

import { useRef, useEffect, useState } from 'react'

interface LogConsoleProps {
  logs: string[]
  isRunning: boolean
}

function classifyLine(line: string): 'error' | 'warning' | 'success' | 'info' {
  const lower = line.toLowerCase()
  if (lower.includes('error') || lower.includes('fail') || lower.includes('traceback')) {
    return 'error'
  }
  if (lower.includes('warning') || lower.includes('warn')) {
    return 'warning'
  }
  if (lower.includes('passed') || lower.includes('success') || lower.includes('starting')) {
    return 'success'
  }
  return 'info'
}

export default function LogConsole({ logs, isRunning }: LogConsoleProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [autoScroll, setAutoScroll] = useState(true)
  const [filter, setFilter] = useState('')

  // Auto-scroll to bottom
  useEffect(() => {
    if (autoScroll && containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight
    }
  }, [logs, autoScroll])

  // Handle scroll to detect manual scrolling
  const handleScroll = () => {
    if (!containerRef.current) return
    const { scrollTop, scrollHeight, clientHeight } = containerRef.current
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 50
    setAutoScroll(isAtBottom)
  }

  // Filter logs
  const filteredLogs = filter
    ? logs.filter(line => line.toLowerCase().includes(filter.toLowerCase()))
    : logs

  return (
    <div className="flex flex-col h-full bg-surface rounded-xl border border-surface-light overflow-hidden">
      {/* Toolbar */}
      <div className="flex items-center gap-4 px-4 py-2 border-b border-surface-light bg-surface-dark/50">
        <input
          type="text"
          placeholder="Filter logs..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="flex-1 px-3 py-1.5 bg-surface-dark border border-surface-light rounded
                     text-sm text-white placeholder-gray-500
                     focus:border-neon-cyan focus:ring-1 focus:ring-neon-cyan/50"
        />
        <button
          onClick={() => setAutoScroll(!autoScroll)}
          className={`px-3 py-1.5 text-sm rounded transition-colors
                     ${autoScroll
                       ? 'bg-neon-cyan/20 text-neon-cyan'
                       : 'bg-surface-light text-gray-400 hover:text-white'}`}
        >
          Auto-scroll {autoScroll ? 'ON' : 'OFF'}
        </button>
        <span className="text-xs text-gray-500">
          {filteredLogs.length} / {logs.length} lines
        </span>
      </div>

      {/* Console output */}
      <div
        ref={containerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-auto p-4 font-mono text-sm"
      >
        {filteredLogs.length === 0 ? (
          <div className="text-gray-500 text-center py-8">
            {isRunning ? (
              <span className="flex items-center justify-center gap-2">
                <span className="animate-pulse">●</span>
                Waiting for output...
              </span>
            ) : (
              'No logs yet. Run tests to see output.'
            )}
          </div>
        ) : (
          filteredLogs.map((line, idx) => {
            const lineClass = classifyLine(line)
            return (
              <div
                key={idx}
                className={`console-line ${lineClass} whitespace-pre-wrap break-all`}
              >
                {line}
              </div>
            )
          })
        )}

        {/* Running indicator */}
        {isRunning && (
          <div className="console-line text-neon-cyan animate-pulse mt-2">
            ● Running...
          </div>
        )}
      </div>
    </div>
  )
}
