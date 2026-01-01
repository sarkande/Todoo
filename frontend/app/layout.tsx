import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Todoo - Odoo Test Runner',
  description: 'Modern web UI for running and monitoring Odoo tests',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="antialiased">
        {/* Scan line effect overlay */}
        <div className="fixed inset-0 pointer-events-none z-50 overflow-hidden opacity-30">
          <div className="absolute inset-x-0 h-px bg-gradient-to-r from-transparent via-neon-cyan/50 to-transparent animate-scan-line" />
        </div>

        {/* Main content */}
        <main className="min-h-screen cyber-grid">
          {children}
        </main>
      </body>
    </html>
  )
}
