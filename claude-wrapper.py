#!/usr/bin/env python3
"""
Claude Config Switcher - Auto-configure Claude CLI for different providers
Usage: claude -z, claude -kimi, claude -minimax
"""

import json
import os
import shutil
import sys
from pathlib import Path

# Configuration presets for different providers
PRESETS = {
    "z": {
        "provider": "z.ai",
        "env": {
            "ANTHROPIC_BASE_URL": "https://open.bigmodel.cn/api/paas/v4",
            "ANTHROPIC_AUTH_TOKEN": os.environ.get("Z_API_KEY", ""),
            "ANTHROPIC_MODEL": "glm-4",
        },
    },
    "kimi": {
        "provider": "Kimi",
        "env": {
            "ANTHROPIC_BASE_URL": "https://api.moonshot.cn/v1",
            "ANTHROPIC_AUTH_TOKEN": os.environ.get("KIMI_API_KEY", ""),
            "ANTHROPIC_MODEL": "moonshot-v1-8k",
        },
    },
    "minimax": {
        "provider": "MiniMax",
        "env": {
            "ANTHROPIC_BASE_URL": "https://api.minimax.io/anthropic",
            "ANTHROPIC_AUTH_TOKEN": os.environ.get("MINIMAX_API_KEY", ""),
            "ANTHROPIC_MODEL": "MiniMax-M2.5",
            "API_TIMEOUT_MS": "3000000",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        },
    },
}


def find_claude_bin():
    """Find the real claude binary, skipping this wrapper."""
    this_script = os.path.realpath(__file__)
    for p in os.environ.get("PATH", "").split(os.pathsep):
        candidate = os.path.join(p, "claude")
        real = os.path.realpath(candidate)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK) and real != this_script:
            return candidate
    # Fallback to common locations
    for fallback in ["/opt/homebrew/bin/claude", "/usr/bin/claude", "/usr/local/bin/claude"]:
        if os.path.isfile(fallback):
            return fallback
    print("Could not find claude binary")
    sys.exit(1)


def apply_preset_and_launch(preset_name, extra_args, claude_bin):
    """Set env vars for the provider and exec claude."""
    preset = PRESETS[preset_name]

    for key, value in preset["env"].items():
        os.environ[key] = value

    print(f"Switched to {preset['provider']}")
    print(f"   Model: {preset['env'].get('ANTHROPIC_MODEL', 'default')}")
    print(f"   Base URL: {preset['env'].get('ANTHROPIC_BASE_URL', 'default')}")
    print()

    os.execv(claude_bin, [claude_bin] + extra_args)


def main():
    claude_bin = find_claude_bin()

    # Handle 'auto' subcommand
    if len(sys.argv) > 1 and sys.argv[1] == "auto":
        # Check for claude-auto launcher first
        claude_auto = Path.home() / "bin" / "claude-auto"
        if claude_auto.exists():
            os.execv(str(claude_auto), [str(claude_auto)] + sys.argv[2:])
        else:
            # Fall back to --dangerously-skip-permissions
            os.execv(claude_bin, [claude_bin, "--dangerously-skip-permissions"] + sys.argv[2:])

    # Check for our custom flags before passing through to real claude
    known_flags = {f"-{p}" for p in PRESETS} | {"-list", "-l"}

    if len(sys.argv) > 1 and sys.argv[1] in known_flags:
        flag = sys.argv[1]

        if flag in ("-list", "-l"):
            print("Available providers:")
            for name, preset in PRESETS.items():
                print(f"  -{name}: {preset['provider']} ({preset['env'].get('ANTHROPIC_MODEL', 'N/A')})")
            return

        provider = flag[1:]
        if provider in PRESETS:
            apply_preset_and_launch(provider, sys.argv[2:], claude_bin)
    else:
        os.execv(claude_bin, [claude_bin] + sys.argv[1:])


if __name__ == "__main__":
    main()
