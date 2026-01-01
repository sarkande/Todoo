'use client'

import { useState, useEffect, useRef, useCallback, useMemo } from 'react'
import { useRouter } from 'next/navigation'
import TestConfig from '@/components/tests/TestConfig'
import TestResults from '@/components/tests/TestResults'
import LogConsole from '@/components/logs/LogConsole'
import CoveragePanel from '@/components/coverage/CoveragePanel'
import ModuleSelector from '@/components/tests/ModuleSelector'
import StatsPanel from '@/components/stats/StatsPanel'

interface Container {
  id: string
  name: string
  image: string
  status: string
}

interface TestResult {
  module: string
  test_class: string
  test_method: string
  status: 'passed' | 'failed' | 'error' | 'running'
  timestamp?: string
  duration_ms?: number
  queries?: number
  error_message?: string
  log_lines?: string[]
}

interface Summary {
  total: number
  passed: number
  failed: number
  errors: number
}

interface CoverageData {
  total_statements: number
  total_missing: number
  total_coverage: number
  files: Array<{
    name: string
    path: string
    statements: number
    missing: number
    coverage: number
    missing_lines: string
  }>
}

type TabType = 'logs' | 'results' | 'coverage' | 'stats'

interface TestStats {
  test_class: string
  test_method: string
  duration_ms: number
  queries: number
  status: 'passed' | 'failed' | 'error'
}

export default function Dashboard() {
  const router = useRouter()
  const [container, setContainer] = useState<Container | null>(null)
  const [testTags, setTestTags] = useState('')
  const [dbName, setDbName] = useState('odoo')
  const [httpPort, setHttpPort] = useState(8070)
  const [withCoverage, setWithCoverage] = useState(false)
  const [isRunning, setIsRunning] = useState(false)
  const [logs, setLogs] = useState<string[]>([])
  const [results, setResults] = useState<TestResult[]>([])
  const [summary, setSummary] = useState<Summary | null>(null)
  const [coverage, setCoverage] = useState<CoverageData | null>(null)
  const [activeTab, setActiveTab] = useState<TabType>('logs')

  // Convert test results to stats format for StatsPanel
  const stats = useMemo<TestStats[]>(() => {
    return results
      .filter(r => r.status !== 'running' && (r.duration_ms || r.queries))
      .map(r => ({
        test_class: r.test_class,
        test_method: r.test_method,
        duration_ms: r.duration_ms || 0,
        queries: r.queries || 0,
        status: r.status as 'passed' | 'failed' | 'error'
      }))
  }, [results])
  const [isLargeScreen, setIsLargeScreen] = useState(true)
  const wsRef = useRef<WebSocket | null>(null)

  // Detect screen size
  useEffect(() => {
    const checkScreen = () => {
      setIsLargeScreen(window.innerWidth >= 1280) // xl breakpoint
    }
    checkScreen()
    window.addEventListener('resize', checkScreen)
    return () => window.removeEventListener('resize', checkScreen)
  }, [])

  // Fetch current container
  useEffect(() => {
    const fetchContainer = async () => {
      try {
        const res = await fetch('/api/current-container')
        if (res.ok) {
          const data = await res.json()
          if (data) {
            setContainer(data)
          } else {
            router.push('/')
          }
        }
      } catch {
        router.push('/')
      }
    }
    fetchContainer()
  }, [router])

  const runTests = useCallback(() => {
    if (!testTags.trim() || isRunning) return

    setIsRunning(true)
    setLogs([])
    setResults([])
    setSummary(null)
    setCoverage(null)
    setActiveTab('logs')

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    // In dev mode (port 3000), connect directly to backend on 8080
    const host = window.location.port === '3000' ? 'localhost:8080' : window.location.host
    const ws = new WebSocket(`${protocol}//${host}/ws/run-tests`)
    wsRef.current = ws

    ws.onopen = () => {
      ws.send(JSON.stringify({
        test_tags: testTags,
        db_name: dbName,
        http_port: httpPort,
        with_coverage: withCoverage,
      }))
    }

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data)

      switch (msg.type) {
        case 'log':
          setLogs(prev => [...prev, msg.line])
          break
        case 'test_result':
          setResults(prev => [...prev, msg.result])
          break
        case 'complete':
          setSummary(msg.summary)
          setIsRunning(false)
          if (withCoverage) {
            fetchCoverage()
          }
          break
        case 'error':
          setLogs(prev => [...prev, `[ERROR] ${msg.message}`])
          setIsRunning(false)
          break
      }
    }

    ws.onclose = () => {
      setIsRunning(false)
    }

    ws.onerror = () => {
      setLogs(prev => [...prev, '[ERROR] WebSocket connection failed'])
      setIsRunning(false)
    }
  }, [testTags, dbName, httpPort, withCoverage, isRunning])

  const fetchCoverage = async () => {
    try {
      const res = await fetch('/api/coverage')
      if (res.ok) {
        const data = await res.json()
        setCoverage(data)
      }
    } catch {
      console.error('Failed to fetch coverage')
    }
  }

  const changeContainer = async () => {
    await fetch('/api/current-container', { method: 'DELETE' })
    router.push('/')
  }

  if (!container) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-neon-cyan animate-pulse text-xl">Loading...</div>
      </div>
    )
  }

  return (
    <div className="h-screen flex flex-col overflow-hidden">
      {/* Header */}
      <header className="border-b border-surface-light bg-surface/80 backdrop-blur-md flex-shrink-0">
        <div className="px-4 xl:px-6 py-3 xl:py-4 flex items-center justify-between">
          <div className="flex items-center gap-3 xl:gap-4">
            <button
              onClick={changeContainer}
              className="px-3 py-1.5 xl:px-4 xl:py-2 bg-surface-light hover:bg-surface-lighter rounded-lg
                         transition-colors flex items-center gap-2 text-sm xl:text-base text-gray-300 hover:text-white"
            >
              <span>←</span> <span className="hidden sm:inline">Back</span>
            </button>
            <h1 className="text-xl xl:text-3xl font-bold neon-text-cyan">TODOO</h1>
            <span className="text-gray-500 hidden md:inline">|</span>
            <span className="text-gray-400 text-sm xl:text-lg hidden md:inline">
              {container.name}
            </span>
          </div>

          {summary && (
            <div className="flex items-center gap-3 xl:gap-6 text-sm xl:text-base">
              <span className="text-gray-400 hidden sm:inline">Total: {summary.total}</span>
              <span className="text-neon-green font-medium">{summary.passed} <span className="hidden sm:inline">passed</span></span>
              <span className="text-neon-red font-medium">{summary.failed} <span className="hidden sm:inline">failed</span></span>
              <span className="text-neon-orange font-medium">{summary.errors} <span className="hidden sm:inline">errors</span></span>
            </div>
          )}
        </div>
      </header>

      {/* Main content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left sidebar - Config (hidden on mobile, shown in drawer) */}
        <aside className="hidden lg:flex w-72 xl:w-80 2xl:w-96 border-r border-surface-light flex-shrink-0 flex-col overflow-hidden">
          <div className="flex-1 overflow-y-auto p-3 xl:p-4 space-y-3 xl:space-y-4">
            <TestConfig
              testTags={testTags}
              setTestTags={setTestTags}
              dbName={dbName}
              setDbName={setDbName}
              httpPort={httpPort}
              setHttpPort={setHttpPort}
              withCoverage={withCoverage}
              setWithCoverage={setWithCoverage}
              onRun={runTests}
              isRunning={isRunning}
            />
            <ModuleSelector onTagsChange={setTestTags} />
          </div>
        </aside>

        {/* Main panels area */}
        <main className="flex-1 flex flex-col overflow-hidden">
          {/* Mobile config (shown only on small screens) */}
          <div className="lg:hidden p-3 border-b border-surface-light overflow-y-auto max-h-48">
            <div className="flex gap-2">
              <input
                type="text"
                value={testTags}
                onChange={(e) => setTestTags(e.target.value)}
                placeholder="/ModuleName"
                className="flex-1 px-3 py-2 bg-surface-dark border border-surface-light rounded text-sm"
              />
              <button
                onClick={runTests}
                disabled={isRunning || !testTags.trim()}
                className="px-4 py-2 bg-neon-cyan text-surface-dark rounded font-medium text-sm disabled:opacity-50"
              >
                {isRunning ? '...' : 'Run'}
              </button>
            </div>
          </div>

          {/* Large screens: side by side layout */}
          {isLargeScreen ? (
            <div className="flex-1 flex overflow-hidden">
              {/* Logs panel */}
              <div className="flex-1 flex flex-col overflow-hidden border-r border-surface-light">
                <div className="panel-header flex-shrink-0">
                  <span>Console</span>
                  {logs.length > 0 && (
                    <span className="text-sm text-gray-500">({logs.length} lines)</span>
                  )}
                </div>
                <div className="flex-1 overflow-hidden">
                  <LogConsole logs={logs} isRunning={isRunning} />
                </div>
              </div>

              {/* Results panel */}
              <div className="flex-1 flex flex-col overflow-hidden">
                <div className="panel-header flex-shrink-0">
                  <span>Results</span>
                  <div className="flex items-center gap-3">
                    {results.length > 0 && (
                      <span className="text-sm text-gray-500">({results.length} tests)</span>
                    )}
                    {results.length > 0 && (
                      <button
                        onClick={() => setActiveTab('stats')}
                        className={`px-3 py-1 rounded text-sm transition-colors ${
                          activeTab === 'stats'
                            ? 'bg-neon-violet/30 text-neon-violet'
                            : 'bg-neon-violet/20 hover:bg-neon-violet/30 text-neon-violet'
                        }`}
                      >
                        Stats
                      </button>
                    )}
                    {coverage && (
                      <button
                        onClick={() => setActiveTab('coverage')}
                        className={`px-3 py-1 rounded text-sm transition-colors ${
                          activeTab === 'coverage'
                            ? 'bg-neon-cyan/30 text-neon-cyan'
                            : 'bg-neon-cyan/20 hover:bg-neon-cyan/30 text-neon-cyan'
                        }`}
                      >
                        Coverage {coverage.total_coverage}%
                      </button>
                    )}
                  </div>
                </div>
                <div className="flex-1 overflow-hidden">
                  {activeTab === 'stats' ? (
                    <div className="h-full flex flex-col">
                      <div className="p-2 border-b border-surface-light">
                        <button
                          onClick={() => setActiveTab('results')}
                          className="px-3 py-1 bg-surface-light hover:bg-surface-lighter rounded text-sm"
                        >
                          ← Back to Results
                        </button>
                      </div>
                      <div className="flex-1 overflow-hidden">
                        <StatsPanel stats={stats} />
                      </div>
                    </div>
                  ) : activeTab === 'coverage' && coverage ? (
                    <div className="h-full flex flex-col">
                      <div className="p-2 border-b border-surface-light">
                        <button
                          onClick={() => setActiveTab('results')}
                          className="px-3 py-1 bg-surface-light hover:bg-surface-lighter rounded text-sm"
                        >
                          ← Back to Results
                        </button>
                      </div>
                      <div className="flex-1 overflow-hidden">
                        <CoveragePanel coverage={coverage} />
                      </div>
                    </div>
                  ) : (
                    <TestResults results={results} isRunning={isRunning} />
                  )}
                </div>
              </div>
            </div>
          ) : (
            // Small screens: tabbed layout
            <>
              {/* Tabs */}
              <div className="flex border-b border-surface-light flex-shrink-0">
                <button
                  onClick={() => setActiveTab('logs')}
                  className={`tab-item flex-1 ${activeTab === 'logs' ? 'active' : ''}`}
                >
                  Console
                  {logs.length > 0 && (
                    <span className="ml-1 text-xs text-gray-500">({logs.length})</span>
                  )}
                </button>
                <button
                  onClick={() => setActiveTab('results')}
                  className={`tab-item flex-1 ${activeTab === 'results' ? 'active' : ''}`}
                >
                  Results
                  {results.length > 0 && (
                    <span className="ml-1 text-xs text-gray-500">({results.length})</span>
                  )}
                </button>
                {results.length > 0 && (
                  <button
                    onClick={() => setActiveTab('stats')}
                    className={`tab-item flex-1 ${activeTab === 'stats' ? 'active' : ''}`}
                  >
                    Stats
                  </button>
                )}
                {coverage && (
                  <button
                    onClick={() => setActiveTab('coverage')}
                    className={`tab-item flex-1 ${activeTab === 'coverage' ? 'active' : ''}`}
                  >
                    Cov.
                    <span className="ml-1 text-xs text-neon-cyan">{coverage.total_coverage}%</span>
                  </button>
                )}
              </div>

              {/* Tab content */}
              <div className="flex-1 overflow-hidden">
                {activeTab === 'logs' && (
                  <LogConsole logs={logs} isRunning={isRunning} />
                )}
                {activeTab === 'results' && (
                  <TestResults results={results} isRunning={isRunning} />
                )}
                {activeTab === 'stats' && (
                  <StatsPanel stats={stats} />
                )}
                {activeTab === 'coverage' && (
                  <CoveragePanel coverage={coverage} />
                )}
              </div>
            </>
          )}
        </main>
      </div>
    </div>
  )
}
