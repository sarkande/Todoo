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

export default function CoveragePanel({ coverage }: CoveragePanelProps) {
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
    <div className="bg-surface rounded-xl border border-surface-light overflow-hidden">
      {/* Summary header */}
      <div className="p-6 border-b border-surface-light bg-gradient-to-r from-surface to-surface-light">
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

      {/* Files list */}
      <div className="max-h-[400px] overflow-auto">
        <table className="w-full">
          <thead className="sticky top-0 bg-surface-dark text-xs text-gray-400 uppercase">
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
                className="hover:bg-surface-light/30 transition-colors"
              >
                <td className="px-4 py-3">
                  <div className="font-mono text-sm text-white truncate max-w-xs">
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
      <div className="p-4 border-t border-surface-light">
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
  )
}
