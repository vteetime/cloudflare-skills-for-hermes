#!/usr/bin/env python3
"""
Convert Cloudflare Anthropic-format skills to Hermes Agent format.

Usage:
    python3 convert.py <source_dir> <dest_dir>

Example:
    git clone --depth 1 https://github.com/cloudflare/skills.git /tmp/cf
    python3 convert.py /tmp/cf/skills ./skills

The script:
  1. Reads each SKILL.md from the source
  2. Maps Anthropic frontmatter fields to Hermes format
  3. Preserves all markdown body content unchanged
  4. Copies references/ directories as-is
"""

import re
import sys
import os
import shutil
try:
    import yaml
except ImportError:
    print("Error: PyYAML is required. Install with: pip install pyyaml")
    sys.exit(1)


def convert_skill(src_dir: str, dst_dir: str) -> dict:
    """Convert a single skill directory. Returns stats dict."""
    skill_md = os.path.join(src_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        return {"error": "no SKILL.md"}

    content = open(skill_md).read()

    # Parse frontmatter
    fm_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
    if not fm_match:
        return {"error": "bad frontmatter"}

    orig_fm = yaml.safe_load(fm_match.group(1))
    body = content[fm_match.end():].lstrip()

    # Build Hermes frontmatter
    refs = orig_fm.get("references", [])
    name = orig_fm["name"]
    new_fm = {
        "name": name,
        "description": orig_fm.get("description", ""),
        "version": "1.0.0",
        "author": "Cloudflare",
        "license": "Apache-2.0",
        "metadata": {
            "hermes": {
                "tags": [name],
                "related_skills": refs,
                "source": "https://github.com/cloudflare/skills",
                "note": "Converted from Anthropic Skills format to Hermes format. Original Cloudflare references mapped to related_skills."
            }
        }
    }

    new_yaml = yaml.dump(new_fm, default_flow_style=False, sort_keys=False,
                         allow_unicode=True, width=200)
    new_content = f"---\n{new_yaml}---\n{body}"

    # Write destination
    dst = os.path.join(dst_dir, name)
    os.makedirs(dst, exist_ok=True)
    with open(os.path.join(dst, "SKILL.md"), "w") as f:
        f.write(new_content)

    # Copy references
    src_refs = os.path.join(src_dir, "references")
    ref_count = 0
    if os.path.isdir(src_refs):
        dst_refs = os.path.join(dst, "references")
        if os.path.exists(dst_refs):
            shutil.rmtree(dst_refs)
        shutil.copytree(src_refs, dst_refs)
        ref_count = len(os.listdir(dst_refs))

    desc_len = len(orig_fm.get("description", ""))
    return {
        "name": name,
        "chars": len(new_content),
        "ref_dirs": ref_count,
        "desc_len": desc_len,
        "desc_ok": desc_len <= 1024,
        "related": refs
    }


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    src_base = sys.argv[1]
    dst_base = sys.argv[2]

    if not os.path.isdir(src_base):
        print(f"Error: source directory not found: {src_base}")
        sys.exit(1)

    os.makedirs(dst_base, exist_ok=True)

    total = 0
    for skill_name in sorted(os.listdir(src_base)):
        src = os.path.join(src_base, skill_name)
        if not os.path.isdir(src):
            continue

        result = convert_skill(src, dst_base)
        if "error" in result:
            print(f"  ✗ {skill_name}: {result['error']}")
        else:
            status = "⚠️ " if not result["desc_ok"] else ""
            print(f"  ✓ {status}{result['name']}: {result['chars']:,} chars, "
                  f"{result['ref_dirs']} ref dirs, desc={result['desc_len']} chars")
            total += 1

    print(f"\nConverted {total} skills → {dst_base}")


if __name__ == "__main__":
    main()
