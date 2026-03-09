# dsint

A command-line tool for checking username availability and presence across 50+ platforms simultaneously.

![Python](https://img.shields.io/badge/python-3.7+-blue?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)

---

## Overview

dsint takes a single username and checks it against a curated list of platforms in parallel using multithreading. Results are printed live as they come in and exported to a JSON file when the scan completes.

Built because existing tools were either too slow, too bloated, or unmaintained.

---

## Demo

```
  ██████╗ ███████╗██╗███╗   ██╗████████╗
  ██╔══██╗██╔════╝██║████╗  ██║╚══██╔══╝
  ██║  ██║███████╗██║██╔██╗ ██║   ██║
  ██║  ██║╚════██║██║██║╚██╗██║   ██║
  ██████╔╝███████║██║██║ ╚████║   ██║
  ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝   ╚═╝

  Scanning: johndoe — 50 sites, 20 threads

  ✔  GitHub             https://github.com/johndoe          [4/50]
  ✔  Reddit             https://reddit.com/user/johndoe     [9/50]
  ✘  Instagram          not found                           [13/50]
  ✔  Dev.to             https://dev.to/johndoe              [17/50]
  ...

  Results for: johndoe
  ──────────────────────────────────────────────
  Found on    : 11 / 50 sites
  Time taken  : 4.73s
  Report saved: osint_johndoe_20260309_143021.json
```

---

## Installation

Clone the repo and install the single dependency:

```bash
git clone https://github.com/yourusername/dsint
cd dsint
pip install requests
```

No virtual environment required, though one is always a good idea.

---

## Usage

```bash
python username_scanner.py <username>
```

**Example:**

```bash
python username_scanner.py johndoe
```

---

## Output

Each scan writes a JSON report to the current directory:

```json
{
  "username": "johndoe",
  "scanned_at": "2026-03-09T14:30:21",
  "total_sites": 50,
  "found_count": 11,
  "elapsed_sec": 4.73,
  "profiles": [
    { "site": "GitHub", "url": "https://github.com/johndoe" },
    { "site": "Reddit", "url": "https://reddit.com/user/johndoe" }
  ]
}
```

---

## Supported Platforms

| Category     | Platforms |
|--------------|-----------|
| Development  | GitHub, GitLab, Replit, Codepen, Kaggle, LeetCode, HackerRank, Codeforces, NPM, PyPI, StackOverflow, HackerNews, Dev.to, Hashnode |
| Social       | Twitter/X, Instagram, TikTok, Reddit, Tumblr, Mastodon, Telegram, Discord, Quora |
| Gaming       | Steam, Roblox, Chess.com, Twitch |
| Creative     | Behance, Dribbble, Flickr, 500px, Unsplash, Vimeo, Bandcamp, SoundCloud |
| Professional | LinkedIn, About.me, Gravatar, Keybase, Slack, Medium |
| Other        | Patreon, Ko-fi, Spotify, Last.fm, YouTube, Pinterest, Goodreads, Duolingo |

---

## How It Works

Requests are dispatched across 20 threads simultaneously. For each site, the tool checks the HTTP response code and, when a match is found, scans the page body for common "not found" indicators to filter out false positives before reporting the result.

---

## Requirements

- Python 3.7+
- requests

---

## Contributing

To add a new site, add a single line to the `SITES` dictionary in `username_scanner.py`:

```python
"SiteName": ("https://example.com/{}", 200),
```

Pull requests are welcome.

---

## Disclaimer

This tool is intended for personal and educational use only. Only scan usernames you own or have explicit permission to look up.

---

## License

MIT