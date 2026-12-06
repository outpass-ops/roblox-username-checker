# Roblox Username Checker

A Python-based tool for checking Roblox username availability in bulk through the public registration validation endpoint.

## Features

- Bulk username checking
- Multithreaded execution
- Automatic retry handling
- Rate-limit handling (HTTP 429)
- Resume functionality
- Separate output for available and checked usernames
- Configurable threads and request delay

## Requirements

- Python 3.9+
- `requests`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python roblox_checker.py lista.txt
```

### Options

| Argument | Description | Default |
|---|---|---|
| `-t`, `--threads` | Number of threads | 8 |
| `-o`, `--saida` | Output file | livres.txt |
| `-d`, `--delay` | Extra delay between requests | 0.0 |
| `-q`, `--quiet` | Hide individual results | False |
| `-v`, `--versao` | Display version | 1.0.0 |

Example:

```bash
python roblox_checker.py lista.txt -t 4 -o achados.txt -d 1
```

## Output

- `livres.txt`: Available usernames.
- `checados.txt`: Previously checked usernames.

The checker skips usernames already recorded in these files, allowing interrupted sessions to resume.

## Disclaimer

This project uses a public Roblox registration validation endpoint that is not an officially supported public API. Its behavior and availability may change without notice.

Use responsibly, keep request rates conservative, and respect Roblox's terms of service and rate limits.
