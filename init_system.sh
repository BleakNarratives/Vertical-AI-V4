#!/bin/bash

###############################################################################
# AUTHOR: Claude (Autonomous Agent Protocol)
# FILENAME: init_system.sh
# PATH: /vertical-ai/systems/init_system.sh
# EXTENSION: .sh
#
# Codebase Evolution Engine - System Initialization
# 
# This script sets up the evolution daemon on your Termux/Android system.
# Handles directory creation, permission setup, and optionally auto-start.
###############################################################################

set -e  # Exit on any error

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  CODEBASE EVOLUTION ENGINE - PHASE 1 INITIALIZATION            ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Defaults
VERTICAL_AI_ROOT="${VERTICAL_AI_ROOT:=$HOME/vertical-ai}"
SYSTEMS_DIR="$VERTICAL_AI_ROOT/systems"
STATE_DIR="$VERTICAL_AI_ROOT/.evolution_state"

# Functions
log_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

log_success() {
    echo -e "${GREEN}✓${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

log_error() {
    echo -e "${RED}✗${NC} $1"
}

# Check Python
log_info "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    log_error "Python3 not found. Install Python3 first."
    exit 1
fi
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
log_success "Python $PYTHON_VERSION found"
echo ""

# Create directories
log_info "Creating directory structure..."
mkdir -p "$VERTICAL_AI_ROOT"
mkdir -p "$SYSTEMS_DIR"
mkdir -p "$STATE_DIR"
mkdir -p "$STATE_DIR/../.evolution_logs"
log_success "Directories created"
echo ""

# Check required files
log_info "Checking for daemon files..."
REQUIRED_FILES=(
    "codebase_evolution_daemon.py"
    "idle_detector.py"
    "codebase_graph_scanner.py"
    "file_tracker.py"
    "promise_logger.py"
    "state_manifest.py"
    "dashboard.html"
)

MISSING_FILES=()
for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$SYSTEMS_DIR/$file" ]; then
        MISSING_FILES+=("$file")
    fi
done

if [ ${#MISSING_FILES[@]} -gt 0 ]; then
    log_error "Missing files:"
    for file in "${MISSING_FILES[@]}"; do
        echo "  - $file"
    done
    echo ""
    log_warning "Copy all system files to $SYSTEMS_DIR first"
    exit 1
fi
log_success "All required files present"
echo ""

# Make daemon executable
log_info "Setting executable permissions..."
chmod +x "$SYSTEMS_DIR/codebase_evolution_daemon.py"
log_success "Permissions set"
echo ""

# Test imports
log_info "Testing Python imports..."
cd "$SYSTEMS_DIR"
if python3 -c "import idle_detector, codebase_graph_scanner, file_tracker, promise_logger, state_manifest" 2>/dev/null; then
    log_success "All imports successful"
else
    log_error "Import failed. Check Python path and files."
    exit 1
fi
echo ""

# Test dry run
log_info "Running test analysis cycle..."
if python3 codebase_evolution_daemon.py --dry-run --single-run 2>&1 | head -20; then
    log_success "Test cycle completed"
else
    log_warning "Test cycle had issues (this is OK for first run)"
fi
echo ""

# Setup auto-start (optional)
echo -e "${YELLOW}Would you like to set up auto-start?${NC}"
read -p "Auto-start on Termux boot? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    log_info "Setting up Termux boot script..."
    
    BOOT_DIR="$HOME/.termux/boot"
    mkdir -p "$BOOT_DIR"
    
    BOOT_SCRIPT="$BOOT_DIR/start_evolution.sh"
    cat > "$BOOT_SCRIPT" << 'EOF'
#!/bin/bash
# Codebase Evolution Engine - Auto-start on Termux boot
cd ~/vertical-ai/systems
nohup python3 codebase_evolution_daemon.py > daemon.log 2>&1 &
EOF
    
    chmod +x "$BOOT_SCRIPT"
    log_success "Boot script created at $BOOT_SCRIPT"
else
    log_warning "Skipping auto-start setup"
    echo "To run manually later:"
    echo "  cd $SYSTEMS_DIR"
    echo "  python3 codebase_evolution_daemon.py"
fi
echo ""

# Create environment file
log_info "Creating environment configuration..."
ENV_FILE="$SYSTEMS_DIR/.env"
cat > "$ENV_FILE" << EOF
# Codebase Evolution Engine - Environment Configuration
# Source this file to set environment variables:
#   source .env

export VERTICAL_AI_ROOT="$VERTICAL_AI_ROOT"
export OLLAMA_HOST="http://localhost:11434"
export OLLAMA_MODEL="deepseek"
export BASICNOTE_PATH="$HOME/Documents/BasicNote"
export IDLE_THRESHOLD="300"
export RUN_INTERVAL="30"
export VERBOSE="false"
EOF
log_success "Environment file created at $ENV_FILE"
echo ""

# Summary
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  INITIALIZATION COMPLETE                                       ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}Next Steps:${NC}"
echo ""
echo "1. Source the environment file:"
echo "   source $ENV_FILE"
echo ""
echo "2. Test the daemon:"
echo "   python3 $SYSTEMS_DIR/codebase_evolution_daemon.py --verbose --single-run"
echo ""
echo "3. View the dashboard:"
echo "   python3 -m http.server 8000 --directory $SYSTEMS_DIR"
echo "   Then open: http://localhost:8000/dashboard.html"
echo ""
echo "4. For continuous monitoring:"
echo "   nohup python3 $SYSTEMS_DIR/codebase_evolution_daemon.py > daemon.log 2>&1 &"
echo ""
echo -e "${BLUE}Configuration:${NC}"
echo "  Root Directory:  $VERTICAL_AI_ROOT"
echo "  Systems Dir:     $SYSTEMS_DIR"
echo "  State Dir:       $STATE_DIR"
echo "  Python Version:  $PYTHON_VERSION"
echo ""
echo "For more info, read: $SYSTEMS_DIR/README.md"
echo ""
