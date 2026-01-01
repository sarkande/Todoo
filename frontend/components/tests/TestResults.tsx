'use client'

import { useRef, useEffect, useState } from 'react'

interface TestResult {
  module: string
  test_class: string
  test_method: string
  status: 'passed' | 'failed' | 'error' | 'running'
  timestamp?: string
  error_message?: string
  log_lines?: string[]
}

interface TestResultsProps {
  results: TestResult[]
  isRunning?: boolean
}

type FilterType = 'passed' | 'failed' | 'error'

function getStatusBadge(status: string) {
  switch (status) {
    case 'passed':
      return 'badge-passed'
    case 'failed':
      return 'badge-failed'
    case 'error':
      return 'badge-error'
    case 'running':
      return 'badge-running'
    default:
      return ''
  }
}

function getStatusIcon(status: string) {
  switch (status) {
    case 'passed':
      return '✓'
    case 'failed':
      return '✗'
    case 'error':
      return '⚠'
    case 'running':
      return '●'
    default:
      return '?'
  }
}

function classifyLogLine(line: string): 'error' | 'warning' | 'info' {
  const lower = line.toLowerCase()
  if (lower.includes('error') || lower.includes('fail') || lower.includes('traceback')) {
    return 'error'
  }
  if (lower.includes('warning') || lower.includes('warn')) {
    return 'warning'
  }
  return 'info'
}

export default function TestResults({ results, isRunning = false }: TestResultsProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [activeFilters, setActiveFilters] = useState<Set<FilterType>>(new Set())
  const [autoScroll, setAutoScroll] = useState(true)
  const [expandedTests, setExpandedTests] = useState<Set<string>>(new Set())

  // Auto-scroll when new results arrive
  useEffect(() => {
    if (autoScroll && containerRef.current && isRunning) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight
    }
  }, [results, autoScroll, isRunning])

  const handleScroll = () => {
    if (!containerRef.current) return
    const { scrollTop, scrollHeight, clientHeight } = containerRef.current
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 50
    setAutoScroll(isAtBottom)
  }

  const toggleFilter = (filter: FilterType) => {
    setActiveFilters(prev => {
      const newFilters = new Set(prev)
      if (newFilters.has(filter)) {
        newFilters.delete(filter)
      } else {
        newFilters.add(filter)
      }
      return newFilters
    })
  }

  const toggleExpand = (testKey: string) => {
    setExpandedTests(prev => {
      const newExpanded = new Set(prev)
      if (newExpanded.has(testKey)) {
        newExpanded.delete(testKey)
      } else {
        newExpanded.add(testKey)
      }
      return newExpanded
    })
  }

  const filteredResults = activeFilters.size === 0
    ? results
    : results.filter(r => activeFilters.has(r.status as FilterType))

  if (results.length === 0) {
    return (
      <div className="h-full flex items-center justify-center text-gray-500 bg-surface rounded-xl border border-surface-light">
        <div className="text-center py-12">
          {isRunning ? (
            <>
              <div className="text-5xl mb-4 animate-pulse">⏳</div>
              <p className="text-neon-cyan text-lg">Waiting for test results...</p>
              <p className="text-base mt-2">Results will appear here in real-time</p>
            </>
          ) : (
            <>
              <div className="text-5xl mb-4">🧪</div>
              <p className="text-lg">No test results yet</p>
              <p className="text-base mt-2">Run some tests to see results here</p>
            </>
          )}
        </div>
      </div>
    )
  }

  const passed = results.filter(r => r.status === 'passed').length
  const failed = results.filter(r => r.status === 'failed').length
  const errors = results.filter(r => r.status === 'error').length

  const grouped = filteredResults.reduce((acc, result) => {
    if (!acc[result.module]) {
      acc[result.module] = []
    }
    acc[result.module].push(result)
    return acc
  }, {} as Record<string, TestResult[]>)

  return (
    <div className="bg-surface rounded-xl border border-surface-light overflow-hidden flex flex-col h-full">
      {/* Summary bar */}
      <div className="px-4 py-3 border-b border-surface-light bg-surface-dark/50 flex items-center gap-3 text-base flex-wrap flex-shrink-0">
        <span className="text-gray-400 mr-2">Total: {results.length}</span>

        <button
          onClick={() => toggleFilter('passed')}
          className={`px-3 py-1.5 rounded text-sm font-medium transition-all
                     ${activeFilters.has('passed')
                       ? 'bg-neon-green/30 text-neon-green ring-1 ring-neon-green'
                       : 'bg-surface-light text-neon-green hover:bg-neon-green/10'}`}
        >
          ✓ {passed}
        </button>
        <button
          onClick={() => toggleFilter('failed')}
          className={`px-3 py-1.5 rounded text-sm font-medium transition-all
                     ${activeFilters.has('failed')
                       ? 'bg-neon-red/30 text-neon-red ring-1 ring-neon-red'
                       : 'bg-surface-light text-neon-red hover:bg-neon-red/10'}`}
        >
          ✗ {failed}
        </button>
        <button
          onClick={() => toggleFilter('error')}
          className={`px-3 py-1.5 rounded text-sm font-medium transition-all
                     ${activeFilters.has('error')
                       ? 'bg-neon-orange/30 text-neon-orange ring-1 ring-neon-orange'
                       : 'bg-surface-light text-neon-orange hover:bg-neon-orange/10'}`}
        >
          ⚠ {errors}
        </button>

        {activeFilters.size > 0 && (
          <button
            onClick={() => setActiveFilters(new Set())}
            className="px-3 py-1.5 rounded text-sm text-gray-400 hover:text-white hover:bg-surface-light"
          >
            Clear
          </button>
        )}

        {isRunning && (
          <span className="text-neon-cyan animate-pulse ml-auto">● Running...</span>
        )}
      </div>

      {/* Results list */}
      <div
        ref={containerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-auto"
      >
        {filteredResults.length === 0 ? (
          <div className="text-center py-8 text-gray-500 text-base">
            No results match the selected filters
          </div>
        ) : (
          Object.entries(grouped).map(([module, tests]) => (
            <div key={module} className="border-b border-surface-light last:border-0">
              <div className="px-4 py-3 bg-surface-light/50 sticky top-0 z-10">
                <h3 className="text-base font-semibold text-neon-violet">
                  {module || 'Unknown Module'}
                  <span className="text-gray-500 font-normal ml-2">({tests.length})</span>
                </h3>
              </div>

              <div className="divide-y divide-surface-light/50">
                {tests.map((result, idx) => {
                  const testKey = `${result.test_class}-${result.test_method}-${idx}`
                  const isExpanded = expandedTests.has(testKey)
                  const hasLogs = result.log_lines && result.log_lines.length > 1

                  return (
                    <div key={testKey}>
                      <div
                        className={`px-4 py-3 hover:bg-surface-light/30 transition-colors ${hasLogs ? 'cursor-pointer' : ''}`}
                        onClick={() => hasLogs && toggleExpand(testKey)}
                      >
                        <div className="flex items-start justify-between gap-4">
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2">
                              {hasLogs && (
                                <span className="text-gray-500 text-sm w-4">
                                  {isExpanded ? '▼' : '▶'}
                                </span>
                              )}
                              <span className={`px-2 py-1 rounded text-sm font-mono ${getStatusBadge(result.status)}`}>
                                {getStatusIcon(result.status)}
                              </span>
                              <span className="text-white font-medium text-base truncate">
                                {result.test_class}
                              </span>
                            </div>
                            <div className={`mt-1 text-base text-gray-400 font-mono ${hasLogs ? 'ml-6' : ''}`}>
                              {result.test_method}
                            </div>
                            {result.error_message && (
                              <div className={`mt-2 p-3 bg-neon-red/10 border border-neon-red/30 rounded text-sm text-neon-red font-mono whitespace-pre-wrap ${hasLogs ? 'ml-6' : ''}`}>
                                {result.error_message}
                              </div>
                            )}
                          </div>
                          {result.timestamp && (
                            <div className="text-sm text-gray-500 whitespace-nowrap">
                              {result.timestamp.split(' ')[1]?.split(',')[0] || result.timestamp}
                            </div>
                          )}
                        </div>
                      </div>

                      {/* Expanded logs for this test */}
                      {isExpanded && hasLogs && (
                        <div className="px-4 pb-3">
                          <div className="ml-6 p-3 bg-surface-dark rounded border border-surface-light font-mono text-sm max-h-48 overflow-auto">
                            {result.log_lines?.slice(1).map((line, lineIdx) => {
                              const lineType = classifyLogLine(line)
                              return (
                                <div
                                  key={lineIdx}
                                  className={`py-0.5 whitespace-pre-wrap break-all
                                    ${lineType === 'error' ? 'text-neon-red' : ''}
                                    ${lineType === 'warning' ? 'text-neon-yellow' : ''}
                                    ${lineType === 'info' ? 'text-gray-400' : ''}`}
                                >
                                  {line}
                                </div>
                              )
                            })}
                          </div>
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>
            </div>
          ))
        )}

        {isRunning && results.length > 0 && (
          <div className="px-4 py-3 text-neon-cyan animate-pulse text-base">
            ● Parsing tests...
          </div>
        )}
      </div>
    </div>
  )
}
