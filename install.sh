#!/bin/bash
# Binscatter Explorer Plugin - Cross-platform Installer
# Usage: bash install.sh

set -e

echo "=== Binscatter Explorer Plugin Installer ==="
echo ""

# Detect OS and set .claude path
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
    CLAUDE_DIR="$USERPROFILE/.claude"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    CLAUDE_DIR="$HOME/.claude"
else
    CLAUDE_DIR="$HOME/.claude"
fi

PLUGIN_DIR="$CLAUDE_DIR/plugins/binscatter-explorer"
SETTINGS_FILE="$CLAUDE_DIR/settings.json"

echo "Claude directory: $CLAUDE_DIR"
echo "Plugin directory: $PLUGIN_DIR"
echo ""

# Check if Claude Code is installed
if [ ! -d "$CLAUDE_DIR" ]; then
    echo "ERROR: Claude Code directory not found at $CLAUDE_DIR"
    echo "Please install Claude Code first."
    exit 1
fi

# Create plugins directory if needed
mkdir -p "$CLAUDE_DIR/plugins"

# Get the directory where this script lives
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Copy plugin files
if [ "$SCRIPT_DIR" != "$PLUGIN_DIR" ]; then
    echo "Copying plugin files..."
    mkdir -p "$PLUGIN_DIR"
    cp -r "$SCRIPT_DIR/.claude-plugin" "$PLUGIN_DIR/"
    cp -r "$SCRIPT_DIR/commands" "$PLUGIN_DIR/"
    cp -r "$SCRIPT_DIR/agents" "$PLUGIN_DIR/"
    cp -r "$SCRIPT_DIR/skills" "$PLUGIN_DIR/"
    echo "Plugin files copied."
else
    echo "Plugin already in correct location."
fi

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
pip install binsreg pandas numpy matplotlib 2>/dev/null || pip3 install binsreg pandas numpy matplotlib 2>/dev/null || {
    echo "WARNING: Could not install Python packages automatically."
    echo "Please run: pip install binsreg pandas numpy matplotlib"
}

# Enable plugin in settings.json
echo ""
echo "Enabling plugin in settings..."
if [ -f "$SETTINGS_FILE" ]; then
    # Check if already enabled
    if grep -q '"binscatter-explorer"' "$SETTINGS_FILE" 2>/dev/null; then
        echo "Plugin already registered in settings.json"
    else
        # Add to enabledPlugins using python for safe JSON manipulation
        python3 -c "
import json, sys
try:
    with open('$SETTINGS_FILE', 'r') as f:
        settings = json.load(f)
    if 'enabledPlugins' not in settings:
        settings['enabledPlugins'] = {}
    settings['enabledPlugins']['binscatter-explorer'] = True
    with open('$SETTINGS_FILE', 'w') as f:
        json.dump(settings, f, indent=2)
    print('Plugin enabled in settings.json')
except Exception as e:
    print(f'WARNING: Could not update settings.json automatically: {e}')
    print('Please add manually: \"binscatter-explorer\": true to enabledPlugins in settings.json')
" 2>/dev/null || python -c "
import json
with open('$SETTINGS_FILE', 'r') as f:
    settings = json.load(f)
if 'enabledPlugins' not in settings:
    settings['enabledPlugins'] = {}
settings['enabledPlugins']['binscatter-explorer'] = True
with open('$SETTINGS_FILE', 'w') as f:
    json.dump(settings, f, indent=2)
print('Plugin enabled in settings.json')
" 2>/dev/null || {
        echo "WARNING: Could not update settings.json automatically."
        echo "Please add '\"binscatter-explorer\": true' to enabledPlugins in your settings.json"
    }
    fi
else
    # Create minimal settings.json
    echo '{"enabledPlugins":{"binscatter-explorer":true}}' > "$SETTINGS_FILE"
    echo "Created settings.json with plugin enabled."
fi

echo ""
echo "=== Installation Complete ==="
echo ""
echo "Usage:"
echo "  1. Restart Claude Code"
echo "  2. Type: /binscatter <data_path> \"your research question\""
echo "  3. Or just mention 'binscatter' or 'binsreg' in conversation"
echo ""
echo "For help: /binscatter --help"
