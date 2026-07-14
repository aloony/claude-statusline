# claude-statusline

A tiny, dependency-free status line for [Claude Code](https://docs.anthropic.com/en/docs/claude-code).

It replaces the default footer with a compact, single-line summary of how much
context you're burning and what the current session is costing:

```
ctx 18.8k/200k (9%) · last ↑174 ↓237 · $0.42
```

## What it shows

| Segment              | Meaning                                                                                     |
| -------------------- | ------------------------------------------------------------------------------------------- |
| `ctx 18.8k/200k (9%)`| Current context load vs. the 200k window. This is *new input + cached input* from the last assistant turn — i.e. everything the model is currently "holding in its head." |
| `last ↑174 ↓237`     | The most recent turn's token usage: `↑` = new (non-cached) input tokens sent, `↓` = output tokens generated. |
| `$0.42`              | Total cost of the session so far, in USD, as reported by Claude Code.                        |

If no transcript/usage is available yet (e.g. a brand-new session), the context
segment falls back to `ctx n/a`.

## How it works

Claude Code refreshes the status line by running a command and piping a small
JSON blob to it on **stdin** every few hundred milliseconds. The relevant fields
are:

- `transcript_path` — path to the session's JSONL transcript.
- `cost.total_cost_usd` — running session cost.

`statusline.py`:

1. Reads that JSON from stdin.
2. Streams the transcript file line-by-line and grabs the `usage` block of the
   **most recent** assistant message.
3. Computes context load (`input + cache_creation + cache_read`) and formats a
   compact one-liner to stdout.

It's plain Python 3 with **no third-party dependencies**, so there's nothing to
install beyond having `python3` on your `PATH`.

## Installation

1. **Get the script somewhere stable.** Clone this repo (or just copy
   `statusline.py`) to a fixed location, e.g.:

   ```sh
   git clone https://github.com/aloony/claude-statusline.git ~/.claude/claude-statusline
   chmod +x ~/.claude/claude-statusline/statusline.py
   ```

2. **Point Claude Code at it.** Add a `statusLine` block to your Claude Code
   `settings.json` (usually `~/.claude/settings.json`):

   ```json
   {
     "statusLine": {
       "type": "command",
       "command": "python3 ~/.claude/claude-statusline/statusline.py"
     }
   }
   ```

   Use an absolute path (or one that resolves regardless of the working
   directory) so the status line works in every project. If `python3` isn't on
   your `PATH`, use its full path instead.

3. **Reload.** Start a new Claude Code session (or run `/config`) and the footer
   will switch to the compact line.

### Alternative: the `/statusline` command

You can also let Claude Code wire this up for you. In a session, run:

```
/statusline use the script at ~/.claude/claude-statusline/statusline.py
```

and it will edit your `settings.json` accordingly.

## Customizing

- **Different context window.** If you're on a model with a larger window, change
  `CONTEXT_WINDOW` at the top of `statusline.py` (e.g. `1_000_000`).
- **Add/remove segments.** Everything is assembled into the `parts` list in
  `main()`; append or drop entries to taste.

## Requirements

- Python 3 (standard library only)
- Claude Code (any version that supports the `statusLine` command hook)

## License

MIT — see [LICENSE](LICENSE).
