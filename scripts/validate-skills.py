#!/usr/bin/env python3
"""Validate Agent Skills structure, frontmatter, and public-repo privacy/security rules."""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
XML_TAG_RE = re.compile(r"<[A-Za-z/][^>]*>")
UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.IGNORECASE)
USERS_PATH_RE = re.compile(r"/Users/[A-Za-z0-9_.-]+")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")

ALLOWED_EMAIL_DOMAINS = {
    "example.com",
    "example.org",
    "example.net",
    "users.noreply.github.com",
}

PRIVATE_IP_PATTERNS = [
    ("RFC1918 192.168.x.x address", re.compile(r"(?<![0-9.])192\.168\.\d{1,3}\.\d{1,3}(?![0-9.])")),
    ("RFC1918 10.x.x.x address", re.compile(r"(?<![0-9.])10\.\d{1,3}\.\d{1,3}\.\d{1,3}(?![0-9.])")),
    ("RFC1918 172.16-31.x.x address", re.compile(r"(?<![0-9.])172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}(?![0-9.])")),
    ("Tailscale/CGNAT 100.x.x.x address", re.compile(r"(?<![0-9.])100\.\d{1,3}\.\d{1,3}\.\d{1,3}(?![0-9.])")),
]

# Secret prefixes and private key headers assembled dynamically to avoid self-matching.
FORBIDDEN_SECRET_PATTERNS = [
    ("GitHub classic token prefix", "gh" + "p_"),
    ("GitHub OAuth token prefix", "gh" + "o_"),
    ("GitHub user token prefix", "gh" + "u_"),
    ("GitHub server token prefix", "gh" + "s_"),
    ("GitHub refresh token prefix", "gh" + "r_"),
    ("GitHub fine-grained PAT prefix", "github_" + "pat_"),
    ("Cloudflare token prefix", "cf" + "ut_"),
    ("OpenRouter key prefix", "sk-" + "or-"),
    ("Anthropic key prefix", "sk-" + "ant-"),
    ("OpenAI project key prefix", "sk-" + "proj-"),
    ("Tailscale API key prefix", "tskey-" + "api-"),
    ("Tailscale/App token prefix", "AAP" + "Ta-"),
    ("PKCS#8 private key header", "BEGIN " + "PRIVATE KEY"),
    ("OpenSSH private key header", "BEGIN " + "OPENSSH PRIVATE KEY"),
    ("RSA private key header", "BEGIN " + "RSA PRIVATE KEY"),
    ("EC private key header", "BEGIN " + "EC PRIVATE KEY"),
]

# SHA-256 digests of private hostnames, domains, locations, and personal folder names
# so the validator catches accidental leaks without storing private strings in the public repo.
FORBIDDEN_TERM_SHA256 = {
    "8cd357a744defe61184cd65521ae282a48017eece295947db5afbce2fafb9594",
    "542489407bc0a8f06e6cb046a33c29370a4f2874178a6bde39ff929c40e20667",
    "8000daa3eb4ca12124fa35d1a92b395bba7f191f675ee3a1bcc13cf8e4f4c28a",
    "6e0f5e50cfafafa57ad2d2d8f49d8e01917c62b0f6bd5332a3cf13afaeeebf4c",
    "7b055ef0a99f676c2e47841f58e6caef5254318eb8a8d08422c190d95fdca1f6",
    "b4e6bf0156a0ef1c6427f9b2f82654757c7bce8327a9bf2f6afe83b8a5254067",
    "ebdd15d490f62e20b916bec05f799f25345bfaa4058e8938e727b9b4b9cff793",
    "99d4725b2b15649c4649526d056ba318787ec4140201e5769f5c2176a0e2d87d",
    "2297f3f7bcb45dede563d11206573e34f4a4662507c7d1daba778d336b54dcf0",
    "6169a0413b514c199ddc6931ca7aa7b5c674d1dd4466ba8ad5e9bb66fa59aa12",
    "5af00a0777dbd3e820f42c83b286fedee313323348ae9327b0c5e50e9ba115ef",
    "7907d79f0dfa436e132dd2857da4109196c5de5023ebca76460dff8e36c5bfb7",
    "cd69975dacaac87766a113a9fe4f3eb713bdebadad347c0e3605cff1ac2b9dfc",
}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple key: value YAML frontmatter and return (metadata, body)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter '---'")

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")

    meta: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"Unsupported or multiline frontmatter line: {line!r}")
        if line[0].isspace():
            raise ValueError(f"Indented/multiline frontmatter is not allowed: {line!r}")
        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        if val in {"|", ">", "|-", ">-"}:
            raise ValueError(f"Frontmatter field '{key}' must be a single line, got block scalar {val!r}")
        meta[key] = val

    body = "\n".join(lines[end_idx + 1 :])
    return meta, body


def validate_skill_dir(skill_dir: Path) -> list[str]:
    """Validate a single skill directory and return a list of errors."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    rel = skill_md.relative_to(REPO_ROOT)

    if not skill_md.is_file():
        return [f"{skill_dir.relative_to(REPO_ROOT)}: missing SKILL.md"]

    text = skill_md.read_text(encoding="utf-8")
    try:
        meta, body = parse_frontmatter(text)
    except ValueError as exc:
        return [f"{rel}: {exc}"]

    name = meta.get("name", "")
    if not name:
        errors.append(f"{rel}: frontmatter missing 'name'")
    else:
        if name != skill_dir.name:
            errors.append(f"{rel}: frontmatter name {name!r} does not match directory {skill_dir.name!r}")
        if not SKILL_NAME_RE.match(name) or len(name) > 64:
            errors.append(
                f"{rel}: invalid skill name {name!r} (lowercase alphanumeric/single-hyphen segments, <= 64 chars)"
            )

    description = meta.get("description", "")
    if not description:
        errors.append(f"{rel}: frontmatter missing 'description'")
    else:
        if "\n" in description or "\r" in description:
            errors.append(f"{rel}: description must be a single line")
        if len(description) > 1024:
            errors.append(f"{rel}: description exceeds 1024 characters ({len(description)})")
        if XML_TAG_RE.search(description):
            errors.append(f"{rel}: description contains disallowed XML/HTML tags")

    body_lines = body.splitlines()
    if len(body_lines) >= 500:
        errors.append(f"{rel}: body must be < 500 lines (got {len(body_lines)})")

    return errors


def iter_candidate_tokens(line: str) -> list[str]:
    """Extract normalized tokens, host-like chunks, and short phrases for privacy checks."""
    lowered = line.lower()
    candidates: set[str] = set()

    for match in re.findall(r"[a-z0-9][a-z0-9.-]*[a-z0-9]|[a-z0-9]+", lowered):
        candidates.add(match)
        for sub in match.split("."):
            if sub:
                candidates.add(sub)
        for sub in match.split("-"):
            if sub:
                candidates.add(sub)

    words = re.findall(r"[a-z0-9&]+", lowered)
    for n in (2, 3):
        for i in range(len(words) - n + 1):
            candidates.add(" ".join(words[i : i + n]))

    return list(candidates)


def scan_file_privacy(path: Path) -> list[str]:
    """Scan a repository text file for leaked secrets, paths, IPs, emails, or private names."""
    errors: list[str] = []
    rel = path.relative_to(REPO_ROOT)

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []

    for lineno, line in enumerate(content.splitlines(), start=1):
        loc = f"{rel}:{lineno}"

        if USERS_PATH_RE.search(line):
            errors.append(f"{loc}: hardcoded /Users/<name> path found")

        for label, pattern in PRIVATE_IP_PATTERNS:
            if pattern.search(line):
                errors.append(f"{loc}: {label} found")

        for label, prefix in FORBIDDEN_SECRET_PATTERNS:
            if prefix in line:
                errors.append(f"{loc}: {label} found")

        if UUID_RE.search(line):
            errors.append(f"{loc}: hardcoded UUID found")

        for match in EMAIL_RE.finditer(line):
            domain = match.group(1).lower()
            if domain not in ALLOWED_EMAIL_DOMAINS:
                errors.append(f"{loc}: non-example email domain {domain!r} found")

        if path.suffix.lower() == ".md" and "\u2014" in line:
            errors.append(f"{loc}: em dash character found in Markdown prose")

        for token in iter_candidate_tokens(line):
            digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
            if digest in FORBIDDEN_TERM_SHA256:
                errors.append(f"{loc}: forbidden private hostname, domain, or identifier matched")

    return errors


def main() -> int:
    errors: list[str] = []

    if not SKILLS_DIR.is_dir():
        print(f"ERROR: skills directory missing at {SKILLS_DIR}", file=sys.stderr)
        return 1

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        errors.append("No skill directories found under skills/")

    for skill_dir in skill_dirs:
        errors.extend(validate_skill_dir(skill_dir))

    readme_path = REPO_ROOT / "README.md"
    if not readme_path.is_file():
        errors.append("README.md: missing repository README.md")
    else:
        readme_text = readme_path.read_text(encoding="utf-8")
        for skill_dir in skill_dirs:
            expected_link = f"skills/{skill_dir.name}/SKILL.md"
            if expected_link not in readme_text:
                errors.append(f"README.md: missing link to {expected_link}")

    for file_path in sorted(REPO_ROOT.rglob("*")):
        if not file_path.is_file():
            continue
        if ".git" in file_path.parts or "__pycache__" in file_path.parts:
            continue
        errors.extend(scan_file_privacy(file_path))

    if errors:
        print("Validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"Validation PASSED: {len(skill_dirs)} skill(s) checked cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
