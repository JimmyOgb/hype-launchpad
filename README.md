# 🚀 HypeLaunchpad — Real-Time Proof of Hype

> A GenLayer Intelligent Contract that gates token liquidity unlocks behind decentralized AI consensus on genuine community engagement — filtering out sybil bot farms before launch, not after.

[![GenLayer Studio](https://img.shields.io/badge/GenLayer_Studio-Open_Contract-8b5cf6?style=for-the-badge&logoColor=white)](https://studio.genlayer.com/?import-contract=0xF4E434a871F02fBA3050821DbD8f9BBa40FC71aF)
[![Network](https://img.shields.io/badge/Network-GenLayer_Studionet-ec4899?style=for-the-badge)](https://studio.genlayer.com)
[![License](https://img.shields.io/badge/License-MIT-34d399?style=for-the-badge)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Live Deployment](#-live-deployment)
- [How It Works](#-how-it-works)
- [Contract Architecture](#-contract-architecture)
- [Methods](#-methods)
- [Frontend](#-frontend)
- [Getting Started](#-getting-started)
- [Project Structure](#-project-structure)
- [Tech Stack](#-tech-stack)

---

## 🌐 Overview

Standard memecoin launchpads use pure deterministic math — when a bonding curve hits 100%, the token launches. **HypeLaunchpad** adds an intelligent gate: liquidity cannot unlock until GenLayer's multi-validator AI consensus confirms the project has reached a genuine, creator-defined engagement bar — not just bot-farmed metrics.

**How it works in practice:**
1. A creator deploys a launch campaign with a plain-English readiness criteria (e.g. *"Must have an active community forum with 3+ positive developer threads and a public GitHub repo with 5+ commits"*)
2. Once ready to check, anyone can trigger `evaluate_launch_readiness()`
3. Five independent validator nodes fetch the live target URL and judge it against the stated criteria
4. Only on full agreement does the launch flip to `LAUNCHED` — otherwise it stays `PENDING_CRITERIA` and can be re-evaluated later as more evidence accumulates

**Why this matters:** zero external dependencies — no Chainlink oracles, no off-chain cron jobs, no centralized sybil-detection API. The entire qualitative judgment call happens inside GenLayer's validator consensus cycle.

---

## 🚀 Live Deployment

| Resource | Link |
|---|---|
| **Contract on GenLayer Studio** | [0xF4E434a871F02fBA3050821DbD8f9BBa40FC71aF](https://studio.genlayer.com/?import-contract=0xF4E434a871F02fBA3050821DbD8f9BBa40FC71aF) |
| **Network** | GenLayer Studionet |
| **Contract Address** | `0xF4E434a871F02fBA3050821DbD8f9BBa40FC71aF` |

---

## ⚙️ How It Works

```
create_launch(token_name, target_url, criteria_prompt)
        │
        └── campaign stored with status = "PENDING_CRITERIA"

evaluate_launch_readiness(launch_id)
        │
        ├── if already launched → return early, no-op
        │
        └── run_evaluation() inner function
                │
                ├── gl.nondet.web.render(target_url, mode="text")[:3000]
                ├── gl.nondet.exec_prompt(prompt)
                │   5 validator nodes independently judge the scraped
                │   evidence against the creator's plain-English criteria
                │
                └── gl.eq_principle.strict_eq()
                    All 5 nodes must return identical {decision, reason}
                            │
                    ┌───────┴────────┐
                 APPROVE            REJECT
                    │                  │
            is_launched = True   status stays PENDING_CRITERIA
            status = "LAUNCHED"  (can be re-evaluated later)
```

### Why This Beats Pure Bonding-Curve Math

A bonding curve alone can't tell the difference between 500 real community members and 500 sybil wallets recycling the same script. By requiring AI consensus on scraped, real-world evidence (GitHub commit history, forum discussion quality, sentiment authenticity) before unlocking liquidity, sybil farms lose their main exploit: speed without substance.

---

## 🏗️ Contract Architecture

```python
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

class HypeLaunchpad(gl.Contract):
    state: TreeMap[str, str]
```

### Storage Design

Single `TreeMap[str, str]` — required because GenLayer only supports one `TreeMap` per contract:

| Key | Value | Description |
|---|---|---|
| `"owner"` | `"0xOwner…"` | Contract deployer |
| `"count"` | `"3"` | Total launch campaigns created |
| `"launch:{id}"` | JSON string | Full launch campaign record |

### Launch Record Schema

```json
{
  "id":               1,
  "token_name":        "$BUILDR",
  "creator":           "0xCreator...",
  "target_url":        "https://github.com/example/buildr-protocol",
  "criteria_prompt":   "Must have an active community forum...",
  "status":            "LAUNCHED",
  "review_summary":    "Web evidence confirms active developer engagement...",
  "is_launched":       true
}
```

---

## 📌 Methods

### Write Methods

#### `create_launch(token_name, target_url, criteria_prompt) → int`
Creator registers a new token launch campaign. Returns the new launch ID.

```python
token_name:       str   # e.g. "$BUILDR"
target_url:       str   # URL to scrape for proof of hype
criteria_prompt:  str   # plain English readiness criteria
```

#### `evaluate_launch_readiness(launch_id) → str`
Triggers 5-node AI consensus evaluation. Fetches live evidence, judges it against the criteria, and either approves (unlocking liquidity) or rejects (stays pending, can retry later).

### View Methods

#### `get_status(launch_id) → str`
Quick summary: `"Status: LAUNCHED | Token: $BUILDR | Last Review: ..."`

#### `get_launch(launch_id) → str`
Full JSON launch record.

#### `get_total_launches() → str`
Total number of launch campaigns created.

#### `get_owner() → str`
Contract owner address.

---

## 🖥️ Frontend

Degen launchpad aesthetic — dark violet/pink gradient command center:

- **Create Launch panel** — token name, target URL, plain-English criteria input
- **Evaluate Readiness panel** — 5-node consensus animation with live web fetch indicator
- **Verdict card** — green "LAUNCH APPROVED 🚀" or red "LAUNCH REJECTED ⛔" with full AI reasoning
- **Launch Board** — all campaigns as cards, pending (amber) vs launched (green), click to load into evaluator
- **Stats row** — total launches, launched count, pending count, rejection rate
- **Transaction log** — every call with status indicators

### Running locally

```bash
open frontend/index.html
npx serve frontend/
python3 -m http.server 8080 --directory frontend/
```

### Deploying

```bash
netlify deploy --prod --dir frontend/
vercel --prod
```

---

## 🏁 Getting Started

### 1. Open in GenLayer Studio
```
https://studio.genlayer.com/?import-contract=0xF4E434a871F02fBA3050821DbD8f9BBa40FC71aF
```

### 2. Create a Launch Campaign
```
token_name:       $BUILDR
target_url:       https://github.com/example/buildr-protocol
criteria_prompt:  Must have an active community forum discussing the
                  utility or code, with at least 3 distinct positive
                  developer threads, and a public GitHub repo with
                  over 5 commits.
```

### 3. Evaluate Readiness
```
evaluate_launch_readiness(1)
```

### 4. Check Status
```
get_status(1)
→ "Status: LAUNCHED | Token: $BUILDR | Last Review: ..."
```

---

## 📁 Project Structure

```
hype-launchpad/
├── contract/
│   └── hype_launchpad.py      # GenLayer Intelligent Contract
├── frontend/
│   └── index.html             # Launchpad command-center dashboard
├── docs/
│   └── architecture.md        # Storage design, consensus notes
├── .gitignore
├── LICENSE
├── package.json
└── README.md
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Blockchain** | GenLayer (L2, Studionet) |
| **Contract Language** | Python (GenLayer Intelligent Contract) |
| **AI Consensus** | `gl.eq_principle.strict_eq` — 5 validator nodes |
| **Web Data** | `gl.nondet.web.render` → community/GitHub sources |
| **LLM Execution** | `gl.nondet.exec_prompt` (multi-model via OpenRouter) |
| **Storage** | `TreeMap[str, str]` with prefixed key namespacing |
| **Frontend** | Vanilla HTML / CSS / JS — zero dependencies |
| **Fonts** | Sora · JetBrains Mono |

---

## 📜 License

MIT — see [LICENSE](LICENSE) for details.
