# Cloudflare → Hermes Agent Integration Guide

> **Date:** 2026-07-14  
> **Hermes version:** v0.18.0  
> **Source:** [cloudflare/skills](https://github.com/cloudflare/skills) + [Cloudflare Agent Setup](https://developers.cloudflare.com/agent-setup/prompt.md)

Complete setup for using Cloudflare's development tools (MCP servers + Skills) inside Hermes Agent.

---

## Part 1: MCP Servers

### Prerequisites

The `mcp` Python SDK must be available in Hermes' environment:

```bash
# Check if mcp is installed
python3 -c "from mcp import ClientSession; print('OK')"

# If not, install into Hermes' venv:
/path/to/hermes/.venv/bin/pip install mcp
```

### Configuration

Add 5 Cloudflare MCP servers to Hermes config:

```bash
hermes config set mcp_servers.cloudflare.url "https://mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-docs.url "https://docs.mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-bindings.url "https://bindings.mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-builds.url "https://builds.mcp.cloudflare.com/mcp"
hermes config set mcp_servers.cloudflare-observability.url "https://observability.mcp.cloudflare.com/mcp"
```

### Server Details

| Server | URL | Auth | Purpose |
|--------|-----|------|---------|
| `cloudflare` | `mcp.cloudflare.com/mcp` | OAuth | Cloudflare API operations |
| `cloudflare-docs` | `docs.mcp.cloudflare.com/mcp` | **None** | Documentation search |
| `cloudflare-bindings` | `bindings.mcp.cloudflare.com/mcp` | OAuth | Worker bindings management |
| `cloudflare-builds` | `builds.mcp.cloudflare.com/mcp` | OAuth | Build & deploy management |
| `cloudflare-observability` | `observability.mcp.cloudflare.com/mcp` | OAuth | Logs & monitoring |

- **`cloudflare-docs`** is public — works immediately with no auth.
- Other 4 require OAuth — the flow triggers automatically on first tool use.
- Requires agent restart (`/reset` or new session) for tools to become available.

### Verification

```bash
hermes mcp list
# Should show all 5 servers with status "✓ enabled"
```

---

## Part 2: Skills Conversion

### Format Mapping

Both Anthropic Skills and Hermes Skills use `SKILL.md` with YAML frontmatter. The differences are minimal:

| Field | Cloudflare (Anthropic) | Hermes |
|-------|----------------------|--------|
| `name` | ✅ Required | ✅ Required (≤64 chars) |
| `description` | ✅ Required | ✅ Required (≤1024 chars) |
| `references` | Lists dependent skills | → `metadata.hermes.related_skills` |
| `version` | ❌ | Added: `1.0.0` |
| `author` | ❌ | Added: `Cloudflare` |
| `license` | ❌ | Added: `Apache-2.0` |
| `metadata.hermes` | ❌ | Added: tags, related_skills, source, note |
| `references/` dir | Product docs | ✅ Natively supported |

### Conversion Script

```python
import re, yaml, os, shutil

SRC_BASE = "/tmp/cloudflare-skills/skills"
DST_BASE = os.path.expanduser("~/.hermes/skills")  # or profile skills dir

for skill_name in os.listdir(SRC_BASE):
    src = f"{SRC_BASE}/{skill_name}"
    skill_md = f"{src}/SKILL.md"
    if not os.path.isfile(skill_md):
        continue
    
    content = open(skill_md).read()
    fm_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
    orig_fm = yaml.safe_load(fm_match.group(1))
    body = content[fm_match.end():].lstrip()
    
    new_fm = {
        "name": orig_fm["name"],
        "description": orig_fm.get("description", ""),
        "version": "1.0.0",
        "author": "Cloudflare",
        "license": "Apache-2.0",
        "metadata": {
            "hermes": {
                "tags": [skill_name],
                "related_skills": orig_fm.get("references", []),
                "source": "https://github.com/cloudflare/skills",
                "note": "Converted from Anthropic Skills format to Hermes format."
            }
        }
    }
    
    new_yaml = yaml.dump(new_fm, default_flow_style=False, sort_keys=False, 
                         allow_unicode=True, width=200)
    new_content = f"---\n{new_yaml}---\n{body}"
    
    dst = f"{DST_BASE}/{skill_name}"
    os.makedirs(dst, exist_ok=True)
    with open(f"{dst}/SKILL.md", "w") as f:
        f.write(new_content)
    
    # Copy references if present
    src_refs = f"{src}/references"
    if os.path.isdir(src_refs):
        shutil.copytree(src_refs, f"{dst}/references", dirs_exist_ok=True)
```

### Skills Converted

| # | Skill | Size | Refs | Description |
|---|-------|------|------|-------------|
| 1 | `cloudflare` | 9,052 chars | 63 dirs (320 files) | Comprehensive platform skill — Workers, Pages, D1, R2, KV, AI, Queues, WAF, etc. |
| 2 | `agents-sdk` | 12,362 chars | 19 dirs | Building AI agents on Cloudflare |
| 3 | `cloudflare-email-service` | 8,177 chars | 5 dirs | Email routing & Email Workers |
| 4 | `cloudflare-one` | 22,530 chars | — | Zero Trust / Cloudflare One platform |
| 5 | `cloudflare-one-migrations` | 12,609 chars | — | Migrating to Cloudflare One |
| 6 | `durable-objects` | 6,113 chars | 3 dirs | Stateful serverless compute |
| 7 | `sandbox-sdk` | 6,013 chars | 2 dirs | Cloudflare Sandbox SDK |
| 8 | `turnstile-spin` | 17,674 chars | 6 dirs | Turnstile CAPTCHA alternative |
| 9 | `web-perf` | 8,431 chars | — | Web performance optimization |
| 10 | `workers-best-practices` | 7,297 chars | 2 dirs | Workers patterns & anti-patterns |
| 11 | `wrangler` | 18,596 chars | — | Wrangler CLI reference |

### Key Learnings

1. **Skill directory placement matters.** On this profile setup, skills must go in the profile's skills directory (`/opt/data/profiles/router/skills/`) rather than the global `~/.hermes/skills/`. Check with `hermes skills list` to confirm discovery.

2. **Session caching.** `skill_view()` only sees skills loaded at session start. New skills appear in `hermes skills list` immediately but require `/reset` or a new session for `skill_view`.

3. **`references:` becomes `related_skills`.** The Cloudflare `references:` frontmatter field (which lists other skill dependencies) maps naturally to Hermes' `metadata.hermes.related_skills`.

4. **`references/` directories work natively.** Hermes' `skill_view(name, file_path='references/...')` supports the same progressive disclosure pattern as Anthropic Skills.

5. **Description length is the only hard constraint.** At 1,024 chars max, most Cloudflare descriptions fit comfortably. None required truncation.

6. **No body changes needed.** The markdown content (decision trees, product indexes, command references) works as-is.

### Verification

```bash
# List all Cloudflare skills
hermes skills list | grep -E "cloudflare|agents-sdk|durable|sandbox|turnstile|web-perf|workers-best|wrangler"

# Should show all 11 with "local" source and "enabled" status
```

### Updating

To pull the latest Cloudflare skills and reconvert:

```bash
cd /tmp && rm -rf cloudflare-skills
git clone --depth 1 https://github.com/cloudflare/skills.git cloudflare-skills
# Re-run the conversion script above
```

---

## Part 3: Putting It All Together

Once both MCP servers and skills are configured, Hermes has:

- **5 MCP servers** for live Cloudflare API operations (deploy, manage, observe)
- **11 Skills** for guided development workflows across the entire Cloudflare platform
- **63 reference directories** with API docs, patterns, gotchas, and configuration guides

Start a new session (`/reset`) to load everything, then use `hermes -s cloudflare` to preload the platform skill.
