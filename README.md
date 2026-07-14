# Cloudflare Skills for Hermes Agent

[![Skills](https://img.shields.io/badge/skills-11-blue)](./skills/)
[![Hermes](https://img.shields.io/badge/hermes-v0.18%2B-green)](https://github.com/NousResearch/hermes-agent)
[![License](https://img.shields.io/badge/license-MIT-purple)](./LICENSE)
[![Source](https://img.shields.io/badge/source-cloudflare%2Fskills-orange)](https://github.com/cloudflare/skills)

**Official Cloudflare development skills, converted for Hermes Agent.**

Build, deploy, and manage applications on the Cloudflare platform — Workers, Pages, D1, R2, KV, AI, Queues, Durable Objects, WAF, Turnstile, and more — all from within Hermes Agent.

---

## What's Included

### 11 Skills covering the entire Cloudflare platform

| Skill | What it teaches |
|-------|----------------|
| **[cloudflare](./skills/cloudflare/)** | **Comprehensive platform skill** — 63 reference docs covering Workers, Pages, D1, R2, KV, AI, Queues, WAF, networking, security, and IaC |
| **[agents-sdk](./skills/agents-sdk/)** | Building stateful AI agents on Cloudflare with the Agents SDK |
| **[durable-objects](./skills/durable-objects/)** | Stateful serverless compute — coordination, real-time, consistency |
| **[wrangler](./skills/wrangler/)** | Wrangler CLI — dev, deploy, tail, secrets, environments |
| **[workers-best-practices](./skills/workers-best-practices/)** | Patterns, anti-patterns, and optimization for Cloudflare Workers |
| **[turnstile-spin](./skills/turnstile-spin/)** | Turnstile CAPTCHA alternative — widget, server-side validation, React |
| **[cloudflare-one](./skills/cloudflare-one/)** | Zero Trust platform — Access, Gateway, Tunnel, WARP |
| **[cloudflare-one-migrations](./skills/cloudflare-one-migrations/)** | Migrating existing infrastructure to Cloudflare One |
| **[cloudflare-email-service](./skills/cloudflare-email-service/)** | Email Routing and Email Workers |
| **[sandbox-sdk](./skills/sandbox-sdk/)** | Cloudflare Sandbox — browser automation, isolated execution |
| **[web-perf](./skills/web-perf/)** | Web performance optimization and observability |

### Plus 5 MCP Servers

Configure Hermes to connect directly to Cloudflare's APIs:

```bash
hermes config set mcp_servers.cloudflare.url "https://mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-docs.url "https://docs.mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-bindings.url "https://bindings.mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-builds.url "https://builds.mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-observability.url "https://observability.mcp.cloudflare.com/mcp"
```

Full setup guide: [CLOUDFLARE-HERMES-INTEGRATION.md](./docs/CLOUDFLARE-HERMES-INTEGRATION.md)

---

## Quick Install

### Option 1: Clone into Hermes skills directory

```bash
# Clone this repo
git clone https://github.com/vteetime/cloudflare-skills-for-hermes.git /tmp/cfh

# Copy all skills to your Hermes profile
cp -r /tmp/cfh/skills/* ~/.hermes/skills/

# Reload (in Hermes session)
/reload-skills
```

### Option 2: Clone into Hermes project

```bash
cd ~/projects
git clone https://github.com/vteetime/cloudflare-skills-for-hermes.git

# Add to Hermes' skill search path
hermes config set skills.external_dirs "['$(pwd)/cloudflare-skills-for-hermes/skills']"
```

### Verify

```bash
hermes skills list | grep -E "cloudflare|agents-sdk|durable|wrangler"
# Should show all 11 skills as "enabled"
```

Then in a Hermes session:

```
/skill cloudflare
```

---

## How to Use

Once installed, Hermes can help you with:

- **"Build a Cloudflare Worker that proxies API requests"** — loads `workers-best-practices` + `wrangler`
- **"Set up a D1 database with Durable Objects"** — loads `cloudflare` (with D1 + DO references)
- **"Deploy a Turnstile-protected form"** — loads `turnstile-spin`
- **"Migrate our VPN to Cloudflare One"** — loads `cloudflare-one-migrations`
- **"Create an AI agent with the Agents SDK"** — loads `agents-sdk`

The skills contain decision trees, API references, configuration patterns, and gotchas — they guide Hermes to use the right Cloudflare product with the correct API shapes and limits.

---

## How It Was Converted

These skills originate from [cloudflare/skills](https://github.com/cloudflare/skills), published in the **Anthropic Agent Skills** format. The conversion to Hermes format is straightforward because both use `SKILL.md` with YAML frontmatter + Markdown body.

The only changes made:
1. Added `version`, `author`, `license` fields (Hermes peer convention)
2. Mapped `references:` → `metadata.hermes.related_skills`
3. Added `metadata.hermes` with tags, source attribution, and conversion note

**Zero changes** to the markdown body content. All decision trees, product indexes, API references, and gotchas are preserved exactly as Cloudflare wrote them.

See [docs/CLOUDFLARE-HERMES-INTEGRATION.md](./docs/CLOUDFLARE-HERMES-INTEGRATION.md) for the full conversion methodology.

### Updating from Upstream

```bash
# Clone the latest Cloudflare skills
git clone --depth 1 https://github.com/cloudflare/skills.git /tmp/cf-upstream

# Run the conversion script
python3 convert.py /tmp/cf-upstream/skills ./skills

# Commit and push
git add skills/
git commit -m "sync: update from cloudflare/skills upstream"
git push
```

---

## Requirements

- **Hermes Agent** v0.18.0 or later
- **MCP SDK** (`mcp` Python package) for MCP server support — pre-installed in Hermes' venv

---

## Credits

- **Skills source:** [cloudflare/skills](https://github.com/cloudflare/skills) — Apache 2.0
- **Conversion:** Automated mapping from Anthropic Skills format to Hermes format
- **Hermes Agent:** [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)

---

## License

MIT — see [LICENSE](./LICENSE)
