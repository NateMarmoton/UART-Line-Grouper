
# UART Line Grouper

This Saleae High Level Analyzer groups UART bytes into a single output row per line.
It is intended to run on top of the built-in Async Serial low level analyzer.

## What it does

- Buffers incoming Async Serial `data` bytes.
- Emits one HLA frame when a line ending is received.
- Output frame text is the collected line content (without the line ending).

## Setup in Logic 2

1. Add and configure an Async Serial analyzer on your UART channel.
2. Add this High Level Analyzer and select the Async Serial analyzer as its input.
3. Choose the `line_ending` setting:
   - `LF` for `\n`
   - `CRLF` for `\r\n`
   - `CR` for `\r`
   - `Any CR/LF` for either `\r` or `\n` (with `\r\n` treated as one line break)

## Notes

- Non-`data` Async Serial frames are ignored.
- If capture ends without a newline, the final partial line remains buffered and is not emitted.

  