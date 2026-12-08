# OS Compatibility -- Player-Facing

What you need to run a hintforge guide on your machine, on a per-OS basis. Runtime-specific caveats (Claude Code, Cowork, browser claude.ai, Codex, OpenClaw) live with each runtime's [installation documentation](https://github.com/hintforge/reader/tree/main/docs/install). For the full portability matrix + adaptation roadmap aimed at maintainers and porters, see the [builder skill's `os_compatibility.md`](https://github.com/hintforge/builder/blob/main/os_compatibility.md).

## Verified-running setup

Verified against a real per-game guide running on:

- **OS:** Windows 11 Pro
- **AI bot:** Claude Code (CLI) + Claude Desktop, Pro/Max tier
- **TTS:** `edge-tts` neural voices via a PowerShell Stop hook (needs network; no other engine, so if it fails the reply is not spoken)
- **PTT:** Whisper local transcription via AutoHotkey hotkey

Everything else is **untested but designed to be portable** -- markdown core works anywhere, OS-specific add-ons need adaptation.

## Known gaps

- **TTS / read-aloud** is Windows + edge-tts only today (network required; no fallback engine). Mac (`say`) and Linux (`piper` / `espeak`) variants are roadmap.
- **PTT** assumes AutoHotkey, which is Windows-only. Mac/Linux users skip the module.
- **Screenshots** (`tools/screenshot/`) are Windows-only. Mac/Linux are not supported yet.
- **Save-watcher default paths** only enumerated for Windows. Mac (`~/Library/Application Support/...`) and Linux (`~/.local/share/...` or Proton compat-data) need per-game research; setup wizard accepts a custom path.
- **PowerShell snippets** in some scripts (timestamp generation, file sanity checks). Trivial to translate to bash but unwritten.
- **No installer wrapper yet** -- setup runs via the natural-language paste prompt in the README.

## Honest disclosure for shared guides

If you publish a per-game guide built with hintforge to GitHub, include a "Tested on:" line in its README so receivers know what to expect:

```
Tested on: Windows 11 + Claude Code + Cowork
Likely-works on: Mac/Linux + Claude Code, Claude Desktop, Cursor, any markdown-aware AI agent
Known gaps: TTS hook is Windows-only; save_watcher paths assume Windows defaults
```

This sets honest expectations and invites contribution to fill gaps. The full bot-compatibility bar and adaptation roadmap (for porters) lives in the maintainer-facing companion doc.

## Runtime caveats

Runtime-specific limitations (Cowork session-scoping, browser claude.ai persistence, etc.) live with each runtime's install doc rather than in this OS-only matrix: [Claude Code](https://github.com/hintforge/reader/blob/main/docs/install/claude-code.md), [Codex](https://github.com/hintforge/reader/blob/main/docs/install/codex.md), and [OpenClaw](https://github.com/hintforge/reader/blob/main/docs/install/openclaw.md).
