#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WRAPPER="$SCRIPT_DIR/claude-wrapper.py"
TARGET_DIR="$HOME/bin"
TARGET="$TARGET_DIR/claude"

echo "=== cli-model-picker installer ==="
echo ""

# Ensure ~/bin exists
mkdir -p "$TARGET_DIR"

# Install wrapper
cp "$WRAPPER" "$TARGET"
chmod +x "$TARGET"
echo "Installed wrapper to $TARGET"

# Detect shell config file
if [ -n "$ZSH_VERSION" ] || [ "$SHELL" = "/bin/zsh" ]; then
    SHELL_RC="$HOME/.zshrc"
else
    SHELL_RC="$HOME/.bashrc"
fi

# Add ~/bin to PATH if not already there
if ! grep -q 'HOME/bin' "$SHELL_RC" 2>/dev/null; then
    echo '' >> "$SHELL_RC"
    echo '# cli-model-picker: add ~/bin to PATH' >> "$SHELL_RC"
    echo 'export PATH="$HOME/bin:$PATH"' >> "$SHELL_RC"
    echo "Added ~/bin to PATH in $SHELL_RC"
fi

# Add shortcut aliases if not already there
if ! grep -q 'alias minimax=' "$SHELL_RC" 2>/dev/null; then
    echo '' >> "$SHELL_RC"
    echo '# cli-model-picker: shortcut aliases' >> "$SHELL_RC"
    echo 'alias minimax="claude -minimax"' >> "$SHELL_RC"
    echo 'alias kimi="claude -kimi"' >> "$SHELL_RC"
    echo "Added minimax/kimi aliases to $SHELL_RC"
fi

echo ""
echo "Done! Restart your shell or run: source $SHELL_RC"
echo ""
echo "Usage:"
echo "  claude -minimax    Switch to MiniMax M2.5"
echo "  claude -kimi       Switch to Kimi"
echo "  claude -z          Switch to z.ai"
echo "  claude -l          List available providers"
echo "  minimax            Shortcut for claude -minimax"
echo "  kimi               Shortcut for claude -kimi"
echo ""
echo "Set your API keys in $SHELL_RC:"
echo "  export MINIMAX_API_KEY=\"your-key\""
echo "  export KIMI_API_KEY=\"your-key\""
echo "  export Z_API_KEY=\"your-key\""
