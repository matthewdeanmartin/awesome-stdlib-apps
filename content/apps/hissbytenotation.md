Title: Hiss Byte Notation
App: hissbytenotation
Slug: hissbytenotation
Tagline: Python literals as a data format
Category: Developer tools
Schema: DeveloperApplication
Docs: https://github.com/matthewdeanmartin/hissbytenotation#readme
Description: Read, convert and compare data written as Python literals, such as a printed dict. A library, a command and a desktop explorer.

## What it does

- Loads text that looks like a Python dict or list, using `ast.literal_eval`.
- Converts between Python literals, JSON and other formats.
- The window shows each feature with your own data.

Some modes use `eval`, `exec` or Pickle. Use those only with data you trust.

## What packages would add

- `glom` for queries and edits by path.
- `black` for formatting.
- `cerberus` for checking data against a schema.
