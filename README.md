# emoji-list-generator

AI-powered markdown emoji list generator CLI.

## What it does

Paste a markdown bullet list into the CLI, let GitHub Copilot pick one relevant emoji per item, print the rewritten list, and copy the result to your macOS clipboard.

Input:

```markdown
- ship feature
* write tests
```

Output:

```markdown
🚢 ship feature
🧪 write tests
```

## Requirements

- Python 3.11+
- macOS (`pbcopy` is used for clipboard support)
- A GitHub Copilot account or compatible Copilot SDK authentication

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e '.[dev]'
```

Make sure GitHub Copilot authentication is already available to the SDK through your local Copilot CLI login or supported GitHub token environment variables.

## Usage

Run the CLI and paste bullet points, then press `Ctrl-D`:

```bash
emoji-list-generator
```

Or pipe markdown in:

```bash
printf '%s\n' '- ship feature' '* write tests' | emoji-list-generator
```

The rewritten markdown is printed to stdout and also copied to your clipboard.

## Development

Run tests with:

```bash
pytest -q
```
