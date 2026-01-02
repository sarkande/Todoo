import type { Container, TestRun, TestSummary, CoverageReport } from './types'

// In dev mode (port 3000), connect directly to backend on 8080
function getApiBase(): string {
  if (typeof window !== 'undefined' && window.location.port === '3000') {
    return 'http://localhost:8080/api'
  }
  return '/api'
}

const API_BASE = typeof window !== 'undefined' ? getApiBase() : '/api'

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!res.ok) {
    const error = await res.text()
    throw new Error(error || `HTTP ${res.status}`)
  }

  return res.json()
}

// Container API
export async function getContainers(): Promise<Container[]> {
  return fetchJSON<Container[]>('/containers')
}

export async function selectContainer(containerId: string): Promise<Container> {
  return fetchJSON<Container>('/select-container', {
    method: 'POST',
    body: JSON.stringify({ container_id: containerId }),
  })
}

export async function getCurrentContainer(): Promise<Container | null> {
  try {
    return await fetchJSON<Container>('/current-container')
  } catch {
    return null
  }
}

export async function clearCurrentContainer(): Promise<void> {
  await fetch(`${API_BASE}/current-container`, { method: 'DELETE' })
}

// Modules API
export interface Module {
  name: string
  path: string
  test_files: Array<{
    name: string
    classes: string[]
  }>
  test_count: number
  class_count: number
}

export async function getModules(addonsPath?: string): Promise<{ modules: Module[], addons_path: string }> {
  const params = addonsPath ? `?addons_path=${encodeURIComponent(addonsPath)}` : ''
  return fetchJSON(`/modules${params}`)
}

// Results API
export async function getResults(): Promise<TestRun | null> {
  try {
    return await fetchJSON<TestRun>('/results')
  } catch {
    return null
  }
}

export async function getResultsSummary(): Promise<TestSummary | null> {
  try {
    return await fetchJSON<TestSummary>('/results/summary')
  } catch {
    return null
  }
}

// Coverage API
export async function getCoverage(): Promise<CoverageReport> {
  return fetchJSON<CoverageReport>('/coverage')
}

export function getCoverageHtmlUrl(): string {
  return `${API_BASE}/coverage/html`
}

// Export API
export type ExportFormat = 'json' | 'csv' | 'html' | 'pdf'

export function getExportUrl(format: ExportFormat): string {
  return `${API_BASE}/export/${format}`
}

// WebSocket helper
export function getWebSocketUrl(): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  // In dev mode (port 3000), connect directly to backend on 8080
  const host = window.location.port === '3000' ? 'localhost:8080' : window.location.host
  return `${protocol}//${host}/ws/run-tests`
}
