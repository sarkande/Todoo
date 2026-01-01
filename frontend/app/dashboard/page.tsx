'use client'

import { useState, useEffect, useRef, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import TestConfig from '@/components/tests/TestConfig'
import TestResults from '@/components/tests/TestResults'
import LogConsole from '@/components/logs/LogConsole'
import CoveragePanel from '@/components/coverage/CoveragePanel'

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
  error_message?: string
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

type TabType = 'logs' | 'results' | 'coverage'

export default function Dashboard() {
  const router = useRouter()
  const [container, setContainer] = useState<Container | null>(null)
  const [testTags, setTestTags] = useState('')
  const [dbName, setDbName] = useState('odoo')
  const [withCoverage, setWithCoverage] = useState(false)
  const [isRunning, setIsRunning] = useState(false)
  const [logs, setLogs] = useState<string[]>([])
  const [results, setResults] = useState<TestResult[]>([])
  const [summary, setSummary] = useState<Summary | null>(null)
  const [coverage, setCoverage] = useState<CoverageData | null>(null)
  const [activeTab, setActiveTab] = useState<TabType>('logs')
  const wsRef = useRef<WebSocket | null>(null)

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
    const ws = new WebSocket(`${protocol}//${window.location.host}/ws/run-tests`)
    wsRef.current = ws

    ws.onopen = () => {
      ws.send(JSON.stringify({
        test_tags: testTags,
        db_name: dbName,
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
  }, [testTags, dbName, withCoverage, isRunning])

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
        <div className="text-neon-cyan animate-pulse">Loading...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-surface-light bg-surface/80 backdrop-blur-md sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <h1 className="text-2xl font-bold neon-text-cyan">TODOO</h1>
            <span className="text-gray-500">|</span>
            <button
              onClick={changeContainer}
              className="text-gray-400 hover:text-neon-magenta transition-colors"
            >
              {container.name}
              <span className="ml-2 text-xs text-gray-600">({container.image})</span>
            </button>
          </div>

          {summary && (
            <div className="flex items-center gap-4 text-sm">
              <span className="text-gray-400">Total: {summary.total}</span>
              <span className="text-neon-green">{summary.passed} passed</span>
              <span className="text-neon-red">{summary.failed} failed</span>
              <span className="text-neon-orange">{summary.errors} errors</span>
            </div>
          )}
        </div>
      </header>

      {/* Main content */}
      <div className="flex-1 max-w-7xl mx-auto w-full p-4 grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Left panel - Config */}
        <div className="lg:col-span-1">
          <TestConfig
            testTags={testTags}
            setTestTags={setTestTags}
            dbName={dbName}
            setDbName={setDbName}
            withCoverage={withCoverage}
            setWithCoverage={setWithCoverage}
            onRun={runTests}
            isRunning={isRunning}
          />
        </div>

        {/* Right panel - Results */}
        <div className="lg:col-span-2 flex flex-col">
          {/* Tabs */}
          <div className="flex border-b border-surface-light mb-4">
            <button
              onClick={() => setActiveTab('logs')}
              className={`tab-item ${activeTab === 'logs' ? 'active' : ''}`}
            >
              Console
              {logs.length > 0 && (
                <span className="ml-2 text-xs text-gray-500">({logs.length})</span>
              )}
            </button>
            <button
              onClick={() => setActiveTab('results')}
              className={`tab-item ${activeTab === 'results' ? 'active' : ''}`}
            >
              Results
              {results.length > 0 && (
                <span className="ml-2 text-xs text-gray-500">({results.length})</span>
              )}
            </button>
            {(withCoverage || coverage) && (
              <button
                onClick={() => setActiveTab('coverage')}
                className={`tab-item ${activeTab === 'coverage' ? 'active' : ''}`}
              >
                Coverage
                {coverage && (
                  <span className="ml-2 text-xs text-neon-cyan">
                    {coverage.total_coverage}%
                  </span>
                )}
              </button>
            )}
          </div>

          {/* Tab content */}
          <div className="flex-1 min-h-[500px]">
            {activeTab === 'logs' && (
              <LogConsole logs={logs} isRunning={isRunning} />
            )}
            {activeTab === 'results' && (
              <TestResults results={results} />
            )}
            {activeTab === 'coverage' && (
              <CoveragePanel coverage={coverage} />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
