'use client'

import { useState, useEffect } from 'react'

interface CoverageFile {
  name: string
  path: string
  statements: number
  missing: number
  coverage: number
  missing_lines: string
}

interface CoverageData {
  total_statements: number
  total_missing: number
  total_coverage: number
  files: CoverageFile[]
}

interface CoveragePanelProps {
  coverage: CoverageData | null
}

interface FileSourceProps {
  filePath: string
  missingLines: string
  onClose: () => void
}

function getCoverageColor(coverage: number): string {
  if (coverage >= 80) return 'text-neon-green'
  if (coverage >= 60) return 'text-neon-yellow'
  return 'text-neon-red'
}

function getCoverageBarColor(coverage: number): string {
  if (coverage >= 80) return 'bg-neon-green'
  if (coverage >= 60) return 'bg-neon-yellow'
  return 'bg-neon-red'
}

function parseMissingLines(missingLines: string): Set<number> {
  const missing = new Set<number>()
  if (!missingLines) return missing

  const parts = missingLines.split(',').map(p => p.trim())
  for (const part of parts) {
    if (part.includes('-')) {
      const [start, end] = part.split('-').map(n => parseInt(n.trim()))
      for (let i = start; i <= end; i++) {
        missing.add(i)
      }
    } else {
      const num = parseInt(part)
      if (!isNaN(num)) missing.add(num)
    }
  }
  return missing
}

function FileSource({ filePath, missingLines, onClose }: FileSourceProps) {
  const [source, setSource] = useState<string[] | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const missing = parseMissingLines(missingLines)

  // Fetch source code
  useEffect(() => {
    const fetchSource = async () => {
      try {
        const res = await fetch(`/api/coverage/source?path=${encodeURIComponent(filePath)}`)
        if (!res.ok) throw new Error('Failed to load source')
        const data = await res.json()
        setSource(data.lines || [])
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Unknown error')
      } finally {
        setLoading(false)
      }
    }
    fetchSource()
  }, [filePath])

  return (
    <div className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4">
      <div className="bg-surface rounded-xl border border-surface-light w-full max-w-4xl max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-surface-light">
          <div>
            <h3 className="text-white font-medium">{filePath.split('/').pop()}</h3>
            <p className="text-xs text-gray-500">{filePath}</p>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-gray-400 hover:text-white hover:bg-surface-light rounded transition-colors"
          >
            ✕
          </button>
        </div>

        {/* Legend */}
        <div className="px-4 py-2 border-b border-surface-light bg-surface-dark/50 flex items-center gap-4 text-xs">
          <span className="flex items-center gap-2">
            <span className="w-3 h-3 bg-neon-red/30 rounded"></span>
            Missing coverage
          </span>
          <span className="text-gray-500">Missing lines: {missingLines || 'None'}</span>
        </div>

        {/* Source code */}
        <div className="flex-1 overflow-auto font-mono text-sm">
          {loading ? (
            <div className="p-8 text-center text-gray-500 animate-pulse">
              Loading source...
            </div>
          ) : error ? (
            <div className="p-8 text-center text-neon-red">
              {error}
            </div>
          ) : source ? (
            <table className="w-full">
              <tbody>
                {source.map((line, idx) => {
                  const lineNum = idx + 1
                  const isMissing = missing.has(lineNum)
                  return (
                    <tr
                      key={lineNum}
                      className={isMissing ? 'bg-neon-red/20' : 'hover:bg-surface-light/20'}
                    >
                      <td className={`px-3 py-0.5 text-right select-none border-r border-surface-light
                                    ${isMissing ? 'text-neon-red' : 'text-gray-600'}`}>
                        {lineNum}
                      </td>
                      <td className={`px-3 py-0.5 whitespace-pre ${isMissing ? 'text-neon-red' : 'text-gray-300'}`}>
                        {line || ' '}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          ) : (
            <div className="p-8 text-center text-gray-500">
              No source available
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default function CoveragePanel({ coverage }: CoveragePanelProps) {
  const [selectedFile, setSelectedFile] = useState<CoverageFile | null>(null)

  if (!coverage) {
    return (
      <div className="h-full flex items-center justify-center text-gray-500 bg-surface rounded-xl border border-surface-light">
        <div className="text-center py-12">
          <div className="text-4xl mb-4">📊</div>
          <p>No coverage data available</p>
          <p className="text-sm mt-2">Enable coverage and run tests</p>
        </div>
      </div>
    )
  }

  const sortedFiles = [...coverage.files].sort((a, b) => a.coverage - b.coverage)

  return (
    <>
      <div className="bg-surface rounded-xl border border-surface-light overflow-hidden flex flex-col h-full">
        {/* Summary header */}
        <div className="p-6 border-b border-surface-light bg-gradient-to-r from-surface to-surface-light flex-shrink-0">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold text-white mb-1">
                Code Coverage
              </h3>
              <p className="text-sm text-gray-400">
                {coverage.total_statements} statements, {coverage.total_missing} missing
              </p>
            </div>
            <div className="text-right">
              <div className={`text-4xl font-bold ${getCoverageColor(coverage.total_coverage)}`}>
                {coverage.total_coverage}%
              </div>
            </div>
          </div>

          {/* Total progress bar */}
          <div className="mt-4 h-3 bg-surface-dark rounded-full overflow-hidden">
            <div
              className={`h-full ${getCoverageBarColor(coverage.total_coverage)} transition-all duration-500`}
              style={{ width: `${coverage.total_coverage}%` }}
            />
          </div>
        </div>

        {/* Files list - no max-height, uses flex-1 */}
        <div className="flex-1 overflow-auto">
          <table className="w-full">
            <thead className="sticky top-0 bg-surface-dark text-xs text-gray-400 uppercase z-10">
              <tr>
                <th className="text-left px-4 py-3">File</th>
                <th className="text-right px-4 py-3">Stmts</th>
                <th className="text-right px-4 py-3">Miss</th>
                <th className="text-right px-4 py-3 w-32">Coverage</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-surface-light/50">
              {sortedFiles.map((file) => (
                <tr
                  key={file.path}
                  onClick={() => setSelectedFile(file)}
                  className="hover:bg-surface-light/30 transition-colors cursor-pointer"
                >
                  <td className="px-4 py-3">
                    <div className="font-mono text-sm text-white truncate max-w-xs hover:text-neon-cyan transition-colors">
                      {file.name}
                    </div>
                    {file.missing_lines && (
                      <div className="text-xs text-gray-500 mt-1 truncate max-w-xs">
                        Missing: {file.missing_lines}
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right text-sm text-gray-400 font-mono">
                    {file.statements}
                  </td>
                  <td className="px-4 py-3 text-right text-sm text-gray-400 font-mono">
                    {file.missing}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-end gap-2">
                      <div className="w-16 h-2 bg-surface-dark rounded-full overflow-hidden">
                        <div
                          className={`h-full ${getCoverageBarColor(file.coverage)}`}
                          style={{ width: `${file.coverage}%` }}
                        />
                      </div>
                      <span className={`text-sm font-mono ${getCoverageColor(file.coverage)}`}>
                        {file.coverage}%
                      </span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Download button */}
        <div className="p-4 border-t border-surface-light flex-shrink-0">
          <div className="flex items-center gap-2 text-xs text-gray-500 mb-2">
            Click on a file to view source code with coverage highlighting
          </div>
          <a
            href="/api/coverage/html"
            download="coverage_report.zip"
            className="inline-flex items-center gap-2 px-4 py-2 bg-surface-light
                       hover:bg-surface-lighter rounded-lg text-sm text-white
                       transition-colors"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            Download HTML Report
          </a>
        </div>
      </div>

      {/* Source viewer modal */}
      {selectedFile && (
        <FileSource
          filePath={selectedFile.path}
          missingLines={selectedFile.missing_lines}
          onClose={() => setSelectedFile(null)}
        />
      )}
    </>
  )
}
