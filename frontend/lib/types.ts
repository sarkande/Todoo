// Container types
export interface Container {
  id: string
  name: string
  image: string
  status: string
  created?: string
}

// Test types
export type TestStatus = 'passed' | 'failed' | 'error' | 'running'

export interface TestParams {
  test_tags: string
  db_name: string
  db_host?: string
  db_password?: string
  http_port?: number
  with_coverage: boolean
}

export interface TestResult {
  module: string
  test_class: string
  test_method: string
  status: TestStatus
  timestamp?: string
  duration_ms?: number
  queries?: number
  error_message?: string
  log_lines?: string[]
  // Track ERROR/WARNING logs during test execution
  error_log_count?: number
  warning_log_count?: number
}

export interface TestRun {
  id: string
  container: string
  test_tags: string
  started_at: string
  finished_at?: string
  status: TestStatus
  results: TestResult[]
  raw_logs: string[]
}

export interface TestSummary {
  total: number
  passed: number
  failed: number
  errors: number
  modules?: Record<string, ModuleSummary>
}

export interface ModuleSummary {
  passed: number
  failed: number
  error: number
  tests: Array<{
    name: string
    status: string
    error?: string
  }>
}

// Coverage types
export interface CoverageFile {
  name: string
  path: string
  statements: number
  missing: number
  coverage: number
  missing_lines: string
}

export interface CoverageReport {
  total_statements: number
  total_missing: number
  total_coverage: number
  files: CoverageFile[]
}

// WebSocket message types
export type WSMessageType = 'start' | 'log' | 'test_result' | 'complete' | 'error'

export interface WSMessage {
  type: WSMessageType
  [key: string]: unknown
}

export interface WSStartMessage extends WSMessage {
  type: 'start'
  run_id: string
  container: string
  test_tags: string
}

export interface WSLogMessage extends WSMessage {
  type: 'log'
  line: string
}

export interface WSTestResultMessage extends WSMessage {
  type: 'test_result'
  result: TestResult
}

export interface WSCompleteMessage extends WSMessage {
  type: 'complete'
  status: TestStatus
  summary: TestSummary
}

export interface WSErrorMessage extends WSMessage {
  type: 'error'
  message: string
}
