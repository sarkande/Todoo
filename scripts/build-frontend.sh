#!/bin/bash
# Build Next.js frontend and copy to static-v2

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
FRONTEND_DIR="$PROJECT_DIR/frontend"
OUTPUT_DIR="$PROJECT_DIR/odoo_test_runner/static-v2"

echo "🔨 Building frontend..."
cd "$FRONTEND_DIR"

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

# Build
echo "🏗️  Running Next.js build..."
npm run build

# Copy output
echo "📁 Copying to static-v2..."
rm -rf "$OUTPUT_DIR"
cp -r out "$OUTPUT_DIR"

echo "✅ Done! Frontend built to: $OUTPUT_DIR"
echo ""
echo "Run 'todoo' to start the server with the v2 UI"
