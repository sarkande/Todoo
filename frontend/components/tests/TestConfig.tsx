interface TestConfigProps {
  testTags: string
  setTestTags: (value: string) => void
  dbName: string
  setDbName: (value: string) => void
  httpPort: number
  setHttpPort: (value: number) => void
  withCoverage: boolean
  setWithCoverage: (value: boolean) => void
  onRun: () => void
  isRunning: boolean
}

export default function TestConfig({
  testTags,
  setTestTags,
  dbName,
  setDbName,
  httpPort,
  setHttpPort,
  withCoverage,
  setWithCoverage,
  onRun,
  isRunning,
}: TestConfigProps) {
  return (
    <div className="p-6 bg-surface rounded-xl border border-surface-light neon-border">
      <h2 className="text-xl font-semibold text-white mb-6">
        Test Configuration
      </h2>

      {/* Test tags input */}
      <div className="mb-4">
        <label className="block text-sm text-gray-400 mb-2">
          Test Tags
        </label>
        <input
          type="text"
          value={testTags}
          onChange={(e) => setTestTags(e.target.value)}
          placeholder="/ModuleName or /Module:TestClass"
          disabled={isRunning}
          className="w-full px-4 py-3 bg-surface-dark border border-surface-light rounded-lg
                     text-white placeholder-gray-500 font-mono text-sm
                     focus:border-neon-cyan focus:ring-1 focus:ring-neon-cyan/50
                     disabled:opacity-50 disabled:cursor-not-allowed transition-all"
        />
        <p className="mt-1 text-xs text-gray-500">
          Example: /sale, /sale:TestSaleOrder, /sale:TestSaleOrder.test_create
        </p>
      </div>

      {/* Database name */}
      <div className="mb-4">
        <label className="block text-sm text-gray-400 mb-2">
          Database Name
        </label>
        <input
          type="text"
          value={dbName}
          onChange={(e) => setDbName(e.target.value)}
          placeholder="odoo"
          disabled={isRunning}
          className="w-full px-4 py-3 bg-surface-dark border border-surface-light rounded-lg
                     text-white placeholder-gray-500 font-mono text-sm
                     focus:border-neon-cyan focus:ring-1 focus:ring-neon-cyan/50
                     disabled:opacity-50 disabled:cursor-not-allowed transition-all"
        />
      </div>

      {/* Odoo HTTP Port */}
      <div className="mb-4">
        <label className="block text-sm text-gray-400 mb-2">
          Odoo HTTP Port
        </label>
        <input
          type="number"
          value={httpPort}
          onChange={(e) => setHttpPort(parseInt(e.target.value) || 8070)}
          placeholder="8070"
          disabled={isRunning}
          className="w-full px-4 py-3 bg-surface-dark border border-surface-light rounded-lg
                     text-white placeholder-gray-500 font-mono text-sm
                     focus:border-neon-cyan focus:ring-1 focus:ring-neon-cyan/50
                     disabled:opacity-50 disabled:cursor-not-allowed transition-all"
        />
        <p className="mt-1 text-xs text-gray-500">
          Port for Odoo test server (avoid conflicts with running instance)
        </p>
      </div>

      {/* Coverage toggle */}
      <div className="mb-6">
        <label className="flex items-center gap-3 cursor-pointer group">
          <div className="relative">
            <input
              type="checkbox"
              checked={withCoverage}
              onChange={(e) => setWithCoverage(e.target.checked)}
              disabled={isRunning}
              className="sr-only peer"
            />
            <div className={`w-11 h-6 rounded-full transition-all
                            ${withCoverage ? 'bg-neon-cyan/30' : 'bg-surface-light'}
                            peer-focus:ring-2 peer-focus:ring-neon-cyan/50
                            peer-disabled:opacity-50`}>
              <div className={`absolute top-0.5 left-0.5 w-5 h-5 rounded-full transition-all
                              ${withCoverage
                                ? 'translate-x-5 bg-neon-cyan shadow-neon-cyan'
                                : 'bg-gray-400'}`} />
            </div>
          </div>
          <span className="text-sm text-gray-300 group-hover:text-white transition-colors">
            Enable Coverage
          </span>
        </label>
        <p className="mt-1 ml-14 text-xs text-gray-500">
          Generate code coverage report
        </p>
      </div>

      {/* Run button */}
      <button
        onClick={onRun}
        disabled={isRunning || !testTags.trim()}
        className={`w-full py-4 rounded-lg font-semibold text-lg transition-all
                   ${isRunning
                     ? 'bg-neon-cyan/20 text-neon-cyan cursor-not-allowed'
                     : 'bg-neon-cyan text-surface-dark hover:shadow-neon-cyan btn-glow'}
                   disabled:opacity-50 disabled:cursor-not-allowed`}
      >
        {isRunning ? (
          <span className="flex items-center justify-center gap-2">
            <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
            </svg>
            Running Tests...
          </span>
        ) : (
          <span className="flex items-center justify-center gap-2">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Run Tests
          </span>
        )}
      </button>
    </div>
  )
}
