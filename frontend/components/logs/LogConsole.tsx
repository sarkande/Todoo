'use client'

import { useRef, useEffect, useState, useMemo } from 'react'

interface LogConsoleProps {
  logs: string[]
  isRunning: boolean
}

type LogLevel = 'error' | 'warning' | 'success' | 'info'
type FilterLevel = 'all' | 'warnings' | 'errors'

function classifyLine(line: string): LogLevel {
  // Detect Odoo log format: "2026-01-01 18:23:26,775 1709 INFO odoo ..."
  // The log level is the 4th field (after date, time, PID)
  const odooLogMatch = line.match(/^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2},\d+\s+\d+\s+(INFO|WARNING|ERROR|DEBUG)\s+/)

  if (odooLogMatch) {
    const logLevel = odooLogMatch[1]
    if (logLevel === 'ERROR') {
      return 'error'
    }
    if (logLevel === 'WARNING') {
      return 'warning'
    }
    // For INFO logs, check if it's a "Starting" message (success) or contains actual error content
    // But ignore test names that contain "fail" or "warning"
    const messageAfterLevel = line.substring(odooLogMatch[0].length)

    // Check for test result summary: "X failed, Y error(s) of Z tests"
    const testSummaryMatch = messageAfterLevel.match(/(\d+)\s*failed,\s*(\d+)\s*error\(s\)\s*of\s*(\d+)\s*tests/)
    if (testSummaryMatch) {
      const failed = parseInt(testSummaryMatch[1], 10)
      const errors = parseInt(testSummaryMatch[2], 10)
      if (failed === 0 && errors === 0) {
        return 'success'
      }
      return 'error'
    }

    if (messageAfterLevel.includes('Starting ') || messageAfterLevel.includes('passed') || messageAfterLevel.includes('success')) {
      return 'success'
    }
    // Check for actual error indicators in the message content (not test names)
    // Look for patterns like "FAIL:" or "ERROR:" or traceback
    if (/\bFAIL[:\s]|Traceback|Exception:/i.test(messageAfterLevel)) {
      return 'error'
    }
    return 'info'
  }

  // Fallback for non-Odoo log lines
  const lower = line.toLowerCase()
  // Check for explicit error markers (not just the word in any context)
  if (/\berror[:\s]|\bfail[:\s]|traceback|exception:/i.test(line)) {
    return 'error'
  }
  if (/\bwarning[:\s]|\bwarn[:\s]/i.test(line)) {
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
  const [textFilter, setTextFilter] = useState('')
  const [levelFilter, setLevelFilter] = useState<FilterLevel>('all')
  const [copied, setCopied] = useState(false)

  // Count warnings and errors
  const counts = useMemo(() => {
    let warnings = 0
    let errors = 0
    logs.forEach(line => {
      const level = classifyLine(line)
      if (level === 'warning') warnings++
      if (level === 'error') errors++
    })
    return { warnings, errors }
  }, [logs])

  // Auto-scroll to bottom
  useEffect(() => {
    if (autoScroll && containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight
    }
  }, [logs, autoScroll])

  const handleScroll = () => {
    if (!containerRef.current) return
    const { scrollTop, scrollHeight, clientHeight } = containerRef.current
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 50
    setAutoScroll(isAtBottom)
  }

  // Filter logs
  const filteredLogs = useMemo(() => {
    return logs.filter(line => {
      // Text filter
      if (textFilter && !line.toLowerCase().includes(textFilter.toLowerCase())) {
        return false
      }
      // Level filter
      if (levelFilter === 'warnings') {
        const level = classifyLine(line)
        return level === 'warning'
      }
      if (levelFilter === 'errors') {
        const level = classifyLine(line)
        return level === 'error'
      }
      return true
    })
  }, [logs, textFilter, levelFilter])

  // Copy logs to clipboard
  const handleCopy = async () => {
    const text = filteredLogs.join('\n')
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy:', err)
    }
  }

  // Export logs to text file
  const handleExport = () => {
    const text = filteredLogs.join('\n')
    const blob = new Blob([text], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `logs-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.txt`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  return (
    <div className="flex flex-col h-full bg-surface rounded-xl border border-surface-light overflow-hidden">
      {/* Toolbar */}
      <div className="flex items-center gap-2 xl:gap-4 px-3 xl:px-4 py-2 border-b border-surface-light bg-surface-dark/50 flex-shrink-0 flex-wrap">
        <input
          type="text"
          placeholder="Filter..."
          value={textFilter}
          onChange={(e) => setTextFilter(e.target.value)}
          className="flex-1 min-w-32 px-3 py-1.5 xl:py-2 bg-surface-dark border border-surface-light rounded
                     text-sm xl:text-base text-white placeholder-gray-500
                     focus:border-neon-cyan focus:ring-1 focus:ring-neon-cyan/50"
        />

        {/* Level filter buttons */}
        <div className="flex gap-1">
          <button
            onClick={() => setLevelFilter(levelFilter === 'warnings' ? 'all' : 'warnings')}
            className={`px-2 py-1 xl:px-3 xl:py-1.5 text-xs xl:text-sm rounded transition-colors
                       ${levelFilter === 'warnings'
                         ? 'bg-neon-yellow/30 text-neon-yellow ring-1 ring-neon-yellow'
                         : counts.warnings > 0
                           ? 'bg-neon-yellow/10 text-neon-yellow hover:bg-neon-yellow/20'
                           : 'bg-surface-light text-gray-500'}`}
          >
            ⚠ {counts.warnings}
          </button>
          <button
            onClick={() => setLevelFilter(levelFilter === 'errors' ? 'all' : 'errors')}
            className={`px-2 py-1 xl:px-3 xl:py-1.5 text-xs xl:text-sm rounded transition-colors
                       ${levelFilter === 'errors'
                         ? 'bg-neon-red/30 text-neon-red ring-1 ring-neon-red'
                         : counts.errors > 0
                           ? 'bg-neon-red/10 text-neon-red hover:bg-neon-red/20'
                           : 'bg-surface-light text-gray-500'}`}
          >
            ✗ {counts.errors}
          </button>
        </div>

        <button
          onClick={() => setAutoScroll(!autoScroll)}
          className={`px-2 py-1 xl:px-3 xl:py-1.5 text-xs xl:text-sm rounded transition-colors whitespace-nowrap
                     ${autoScroll
                       ? 'bg-neon-cyan/20 text-neon-cyan'
                       : 'bg-surface-light text-gray-400 hover:text-white'}`}
        >
          Auto {autoScroll ? 'ON' : 'OFF'}
        </button>

        {/* Copy and Export buttons */}
        <div className="flex gap-1">
          <button
            onClick={handleCopy}
            disabled={filteredLogs.length === 0}
            className={`px-2 py-1 xl:px-3 xl:py-1.5 text-xs xl:text-sm rounded transition-colors whitespace-nowrap
                       ${copied
                         ? 'bg-neon-green/20 text-neon-green'
                         : filteredLogs.length > 0
                           ? 'bg-surface-light text-gray-400 hover:text-white hover:bg-surface-light/80'
                           : 'bg-surface-light text-gray-600 cursor-not-allowed'}`}
            title="Copier dans le presse-papier"
          >
            {copied ? 'Copié !' : 'Copier'}
          </button>
          <button
            onClick={handleExport}
            disabled={filteredLogs.length === 0}
            className={`px-2 py-1 xl:px-3 xl:py-1.5 text-xs xl:text-sm rounded transition-colors whitespace-nowrap
                       ${filteredLogs.length > 0
                         ? 'bg-surface-light text-gray-400 hover:text-white hover:bg-surface-light/80'
                         : 'bg-surface-light text-gray-600 cursor-not-allowed'}`}
            title="Exporter en fichier texte"
          >
            Exporter
          </button>
        </div>

        <span className="text-xs xl:text-sm text-gray-500 hidden sm:inline">
          {filteredLogs.length}/{logs.length}
        </span>
      </div>

      {/* Console output */}
      <div
        ref={containerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-auto p-3 xl:p-4 font-mono"
      >
        {filteredLogs.length === 0 ? (
          <div className="text-gray-500 text-center py-8">
            {isRunning ? (
              <span className="flex items-center justify-center gap-2">
                <span className="animate-pulse">●</span>
                Waiting for output...
              </span>
            ) : logs.length === 0 ? (
              'No logs yet. Run tests to see output.'
            ) : (
              'No logs match the current filter.'
            )}
          </div>
        ) : (
          filteredLogs.map((line, idx) => {
            const lineClass = classifyLine(line)
            return (
              <div
                key={idx}
                className={`console-line whitespace-pre-wrap break-all
                  ${lineClass === 'error' ? 'text-neon-red bg-neon-red/5 -mx-3 xl:-mx-4 px-3 xl:px-4' : ''}
                  ${lineClass === 'warning' ? 'text-neon-yellow bg-neon-yellow/5 -mx-3 xl:-mx-4 px-3 xl:px-4' : ''}
                  ${lineClass === 'success' ? 'text-neon-green' : ''}
                  ${lineClass === 'info' ? 'text-gray-400' : ''}`}
              >
                {line}
              </div>
            )
          })
        )}

        {/* Running indicator */}
        {isRunning && logs.length > 0 && (
          <div className="console-line text-neon-cyan animate-pulse mt-2">
            ● Running...
          </div>
        )}
      </div>
    </div>
  )
}
