interface TestResult {
  module: string
  test_class: string
  test_method: string
  status: 'passed' | 'failed' | 'error' | 'running'
  timestamp?: string
  error_message?: string
}

interface TestResultsProps {
  results: TestResult[]
}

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

export default function TestResults({ results }: TestResultsProps) {
  if (results.length === 0) {
    return (
      <div className="h-full flex items-center justify-center text-gray-500 bg-surface rounded-xl border border-surface-light">
        <div className="text-center py-12">
          <div className="text-4xl mb-4">🧪</div>
          <p>No test results yet</p>
          <p className="text-sm mt-2">Run some tests to see results here</p>
        </div>
      </div>
    )
  }

  // Group by module
  const grouped = results.reduce((acc, result) => {
    if (!acc[result.module]) {
      acc[result.module] = []
    }
    acc[result.module].push(result)
    return acc
  }, {} as Record<string, TestResult[]>)

  return (
    <div className="bg-surface rounded-xl border border-surface-light overflow-hidden">
      <div className="max-h-[500px] overflow-auto">
        {Object.entries(grouped).map(([module, tests]) => (
          <div key={module} className="border-b border-surface-light last:border-0">
            {/* Module header */}
            <div className="px-4 py-3 bg-surface-light/50 sticky top-0">
              <h3 className="text-sm font-semibold text-neon-violet">
                {module || 'Unknown Module'}
              </h3>
            </div>

            {/* Tests */}
            <div className="divide-y divide-surface-light/50">
              {tests.map((result, idx) => (
                <div
                  key={`${result.test_class}-${result.test_method}-${idx}`}
                  className="px-4 py-3 hover:bg-surface-light/30 transition-colors"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <span className={`px-2 py-0.5 rounded text-xs font-mono ${getStatusBadge(result.status)}`}>
                          {getStatusIcon(result.status)}
                        </span>
                        <span className="text-white font-medium truncate">
                          {result.test_class}
                        </span>
                      </div>
                      <div className="mt-1 text-sm text-gray-400 font-mono">
                        {result.test_method}
                      </div>
                      {result.error_message && (
                        <div className="mt-2 p-2 bg-neon-red/10 border border-neon-red/30 rounded text-sm text-neon-red font-mono">
                          {result.error_message}
                        </div>
                      )}
                    </div>
                    {result.timestamp && (
                      <div className="text-xs text-gray-500 whitespace-nowrap">
                        {result.timestamp}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
