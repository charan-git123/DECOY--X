# DECOY-X 2.0

Active deception platform. Decoys lure attackers into a sealed container, every move is recorded and scored with an explainable rule engine, attackers are profiled and enriched with threat intel, alerts stream to your SIEM and chat, and block rules are generated for an administrator to review. Nothing here ever changes a firewall by itself.

## Quick start
```
pip install -r requirements.txt
python run.py          # prints a first-run admin password, or set ADMIN_PASSWORD
                       # open http://127.0.0.1:5000, sign in, pick a demo scenario, click "Run safe demo"
pytest                 # 33 tests
```
Docker: `cp .env.example .env`, edit secrets, `docker compose up --build`. Decoy on :8080 (`/admin`, `/db`, `/files/`, `/api/v1/status`, `POST /terminal`).

## What is in 2.0
| Area | Feature | Where |
|---|---|---|
| Stealth | Per-seed fake machine: hostname, vendor hardware (Dell/HPE/Supermicro), real-vendor MAC prefixes, kernel, CPU/RAM, uptime in weeks, nginx banner. No hypervisor/container strings in any output (tested). `systemd-detect-virt` says `none`, no `.dockerenv`, `/proc/1/cgroup` clean. | `decoys/fakehost.py` |
| Stealth | Background noise: live-looking `auth.log` and `syslog` (SSH logins, cron, sudo, systemd), changing `ss`/`netstat` peers, growing `/proc/net/dev` counters, load average, free memory. | same |
| Lifecycle | Burn & rebuild: manual, on block approval, or when a session goes idle. Fresh seed gives a new machine identity and new bait files and canary IDs; optional IP pool gives a new address. | `app/lifecycle.py` |
| Adaptive | Unknown shell commands are answered by an LLM via the monitor (decoy has no internet). Attacker text is passed as untrusted data, output is plain text, rate-limited and cached. | `app/adaptive.py` |
| SIEM | CEF over syslog (UDP) and HMAC-signed JSON webhook, every event. | `app/integrations.py` |
| ChatOps | Slack Block Kit alerts with Approve / Reject / Burn buttons (signature verified, user allow-list). Teams adaptive card with a link to the console. | same |
| Identity | Honey users: decoy logins using them raise a critical alert; `POST /api/ingest/ad` takes Windows/AD events (4625, 4624, 4768, 4769, 4776) for real domains. | `app/admin.py` |
| Intel | AbuseIPDB, VirusTotal, Shodan enrichment (public IPs only, cached 24h). Bad reputation adds a named score factor. | `app/intel.py` |
| Profiling | Automated Bot / Script Kiddie / Targeted Human Operator, with the evidence listed. | `app/profiling.py` |
| Tokens | Self-service web beacon, fake API key, Word doc, PDF. Callbacks record IP and user-agent. | `app/canary_tokens.py` |
| RBAC | `analyst` read-only, `admin` deploys/reviews/rebuilds. Sessions, lockout after 5 failures, CSRF header, authenticated live stream. | `app/auth.py` |

## Demo (about 3 minutes)
1. Sign in as admin, run **Demo: automated bot**. Open the incident: profile says bot, intel card shows sample data.
2. Run **Demo: human operator** (about 60 s). Watch the honey user hit go critical, then the canary file. Click the last event and use **Replay session**.
3. Approve the block recommendation. Note the audit trail names you, and the fleet tab shows the decoy was burned and rebuilt.
4. Sign in as an analyst (create one via `POST /api/users`): approve buttons are gone and the API returns 403.
5. Canary tokens tab: create a web beacon, open its URL from another device, see the hit with IP and user-agent.

## Turning integrations on
Set the variables in `.env.example`. Slack: create an app with an incoming webhook, set the interactivity Request URL to `https://<your-host>/integrations/slack/actions`, and put your Slack user ID in `SLACK_ALLOWED_USERS`. Docker rebuilds: set `LIFECYCLE_BACKEND=docker` and run the monitor on the host (`python run.py`) with the docker CLI available; do not mount the docker socket into a container.

## Honest limits
- **Stealth covers what the simulated shell and HTTP server show.** It is not a real OS, so a determined attacker can still find tells (response timing, shallow filesystem, unimplemented commands). Windows-registry masking does not apply: decoys here are Linux, and the Linux equivalents (DMI, cgroups, virt detection) are handled.
- **Containment:** the decoy joins an `exposed` network to publish port 8080, so also block its outbound traffic at the host firewall.
- **New IP on rebuild** only happens if you supply `DECOY_IP_POOL`; otherwise Docker decides.
- **Word and PDF tokens** may be blocked by Protected View or a reader prompt. Web beacon and API-key tokens are the reliable ones. The Teams card links back to the console (Teams incoming webhooks cannot run buttons).
- **Profiling thresholds** are heuristics from timing and technique counts; treat labels as a triage hint, not attribution.
- **Third-party calls** (AbuseIPDB, VirusTotal, Shodan, Slack, Anthropic) and Docker rebuilds are tested only with stand-ins here, not against the live services.
- The dashboard still loads socket.io from a CDN (it falls back to polling); vendor it for air-gapped sites. Put the console behind HTTPS before real use.
