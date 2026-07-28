---
name: optimal-coding
description: Strategies for working within Kilo's output limit to maximize coding efficiency
---

# Optimal Coding Within Output Limits

This skill provides strategies to work effectively within Kilo's output constraints for maximum coding productivity.

## Core Principles

1. **Chunk your work** — Break large tasks into small, focused steps. Each step should produce a single, verifiable change.
2. **Read selectively** — Use `offset` and `limit` parameters on the Read tool instead of reading entire files.
3. **Filter before reading** — Use Grep and Glob to find exactly what you need before reading any file.
4. **Use subagents for exploration** — The Task tool with a subagent can explore codebases and return summarized results without hitting output limits.
5. **Write small, verify small** — Make one edit at a time, verify it works, then move to the next.

## Output Limit Workarounds

### Reading Files
- Use `offset` and `limit` on the Read tool to read only relevant sections
- Use Grep to find specific lines before reading
- Read the smallest possible window that contains the context you need

### Bash Output
- Pipe commands through `Select-Object -First N` or `Select-Object -Last N` to limit output
- Use `rg` (ripgrep) instead of `grep` for faster, more targeted searches
- Use `cmd /c` with specific filtering rather than reading full command output
- For long outputs, redirect to a temp file and read specific sections

### Large File Edits
- For files over 200 lines, read in windows of 50-100 lines at a time
- Make edits to one section at a time
- Use `replaceAll` only when you need to change every occurrence

### Exploration
- Use the Task tool with `subagent_type: explore` for codebase exploration
- Subagents return summarized findings without the full output limit
- Request specific, focused exploration rather than broad surveys

## Workflow Pattern

1. **Plan** — Use Grep/Glob to understand the codebase structure
2. **Read** — Read only the relevant sections of files (use offset/limit)
3. **Edit** — Make one focused change at a time
4. **Verify** — Run a targeted check (lint, typecheck, or specific test)
5. **Repeat** — Move to the next focused change

## Anti-Patterns to Avoid

- Reading entire large files at once
- Running commands that produce unbounded output
- Making multiple unrelated edits in a single step
- Exploring the entire codebase in one tool call
- Using `cat` or `Get-Content` on large files without filtering