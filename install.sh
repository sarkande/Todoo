#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Todoo Installer ===${NC}"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check for Python 3.10+
echo -e "${YELLOW}Checking Python...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    PYTHON_MAJOR=$(echo "$PYTHON_VERSION" | cut -d. -f1)
    PYTHON_MINOR=$(echo "$PYTHON_VERSION" | cut -d. -f2)
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
        echo -e "  ${GREEN}✓${NC} Python $PYTHON_VERSION"
    else
        echo -e "  ${RED}✗${NC} Python 3.10+ required (found $PYTHON_VERSION)"
        exit 1
    fi
else
    echo -e "  ${RED}✗${NC} Python 3 not found"
    exit 1
fi

# Check for Node.js
echo -e "${YELLOW}Checking Node.js...${NC}"
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "  ${GREEN}✓${NC} Node.js $NODE_VERSION"
else
    echo -e "  ${RED}✗${NC} Node.js not found"
    echo -e "  Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi

# Check for npm
echo -e "${YELLOW}Checking npm...${NC}"
if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    echo -e "  ${GREEN}✓${NC} npm $NPM_VERSION"
else
    echo -e "  ${RED}✗${NC} npm not found"
    exit 1
fi

# Build frontend
echo ""
echo -e "${YELLOW}Building frontend...${NC}"
cd "$SCRIPT_DIR/frontend"

if [ ! -d "node_modules" ]; then
    echo "  Installing npm dependencies..."
    npm install --silent
fi

echo "  Building Next.js app..."
npm run build 2>&1 | grep -E "^(Route| ✓|○|┌|├|└|\+|  ├|  └|   Creating|   Linting|   Collecting|   Generating|   Finalizing)" || true

# Copy to static-v2
echo "  Copying to static-v2..."
rm -rf "$SCRIPT_DIR/odoo_test_runner/static-v2"/*
cp -r out/* "$SCRIPT_DIR/odoo_test_runner/static-v2/"
echo -e "  ${GREEN}✓${NC} Frontend built"

# Check for pipx
echo -e "${YELLOW}Checking pipx...${NC}"
if ! command -v pipx &> /dev/null; then
    echo -e "  ${YELLOW}Installing pipx...${NC}"
    brew install pipx 2>/dev/null || python3 -m pip install --user pipx --break-system-packages
    pipx ensurepath 2>/dev/null
    echo -e "  ${GREEN}✓${NC} pipx installed"
else
    echo -e "  ${GREEN}✓${NC} pipx found"
fi

# Install with pipx
echo ""
echo -e "${YELLOW}Installing todoo...${NC}"
cd "$SCRIPT_DIR"

pipx install . --force 2>/dev/null | grep -v "^⚠️" || true
echo -e "  ${GREEN}✓${NC} todoo installed"

# Verify installation
echo ""
echo -e "${GREEN}=== Installation Complete ===${NC}"
echo ""
if command -v todoo &> /dev/null; then
    echo -e "Run ${GREEN}todoo${NC} to start the application."
    echo ""
    echo "Usage:"
    echo "  todoo                    # Start with default settings"
    echo "  todoo --help             # Show all options"
else
    echo -e "${YELLOW}Note: You may need to restart your terminal or run:${NC}"
    echo "  source ~/.bashrc  # or ~/.zshrc"
fi
