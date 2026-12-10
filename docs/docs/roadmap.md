# Roadmap

Pending work on this repository. Each item says what is missing and who it depends on; a closed item is deleted (its history stays in git and the pull requests).

## Contents

<!-- toc -->
- [Docs site](#docs-site)
- [Engineering standards adoption (audit 2026-12-07)](#engineering-standards-adoption-audit-2026-12-07)
  - [Repo settings and metadata](#repo-settings-and-metadata)
  - [1. Agent and git flow text](#1-agent-and-git-flow-text)
  - [2. Enforcement layers](#2-enforcement-layers)
  - [4. Pull request flow into `dev`](#4-pull-request-flow-into-dev)
  - [5. Promotion and release](#5-promotion-and-release)
  - [6. Delivery](#6-delivery)
  - [7. Container dependencies](#7-container-dependencies)
  - [8. AI agents](#8-ai-agents)
  - [10. Environment](#10-environment)
  - [Documentation standard](#documentation-standard)
  - [Security testing](#security-testing)
<!-- tocstop -->

## Docs site

- [ ] **Publish `docs.okroot.co`**: the site does not exist and does not respond; repo-sync lists it as missing in drift issue lumina-w/engineering-standards#58 (`rules/environments.json` docs `prod: null`). Missing: the Vercel project domain and the Cloudflare DNS record. Depends on: the owner, and on a site to deploy (see Delivery below).

## Engineering standards adoption (audit 2026-12-07)

Read-only audit against engineering-standards v1.14.1, taken on 2026-12-08 (UTC) and rechecked on 2026-12-09 against `dev`. Each item is a gap to close, normally through issue #90 `Adopt engineering-standards`. Branch protection details could not be read and are not listed.

### Repo settings and metadata

- [ ] **License detection**: `null` (no `LICENSE` file).
- [ ] **Leftover branches**: `chore/engineering-standards-v0-33-0` (no PR) and `docs/product-catalog-roadmap` behind owner PR #6 (2026-12-01).

### 1. Agent and git flow text

- [ ] **`.claude/shared-git-flow.md`**: missing on `dev`; flow repositories, docs included, carry it (agent standard, "How a repository carries it"). Copy it from the current release.
- [ ] **`AGENTS.md` template sections**: 26 lines, only "agent standard" and "This repository".
- [ ] **`CLAUDE.md` imports**: it imports `@AGENTS.md` and `@.agents/agent-standard.md`, not `@.claude/shared-git-flow.md`.

### 2. Enforcement layers

- [ ] **Layer 1**: no `package.json` and no `.devcontainer/install-standards.sh`.
- [ ] **Layer 3 code owner review on `dev`**: drift issue lumina-w/engineering-standards#58 reports "code owner review, bypass apps: (False, []) (want (True, ['lumina-w-release']))".

### 4. Pull request flow into `dev`

- [ ] **`validate-pr-base` types**: no `auto_merge_enabled`.
- [ ] **Product CI**: `ci.yml` plus the local `product-ci.yml` "Docs hygiene" (`git diff --check`, YAML parse) only; no site build, no `shared-ci-astro.yml`, no docs check.
- [ ] **gitleaks on PR and push**: `pull_request` only.
- [ ] **Claude Code Review**: fails on promotion PR #98.

### 5. Promotion and release

- [ ] **Promotion merges**: run `47947112130` failed; PR #98 is blocked.
- [ ] **Release flow and `CHANGELOG.md`**: no `release.yml`, no tags, no `CHANGELOG.md`; no `versions.json` for the release standard's docs PR.
- [ ] **`stg`/`main` workflows**: `stg` pins `@v0.26.0`, `main` pins `agents@v4`.

### 6. Delivery

- [ ] **Site build and deploy**: nothing to build or deploy yet; start from `templates/astro-documentation/`.

### 7. Container dependencies

- [ ] **Dockerfile, lockfile, `.dockerignore`, devcontainer**: none (no project yet).

### 8. AI agents

- [ ] **Adoption issue**: #90 has 7 sections pending; agent run `47930765676` ended without a PR; stale draft PR #84.

### 10. Environment

- [ ] **Port 4403 and `docs.okroot.localhost`**: no site, nothing listens.

### Documentation standard

- [ ] **README**: `# okroot-docs`, 11 lines; it must be `# OKroot Docs` plus the description and the standard sections.
- [ ] **`SECURITY.md`, `LICENSE`, `CHANGELOG.md`**: missing.
- [ ] **Tables of contents**: missing in `.claude/CHECKPOINT.md`.
- [ ] **docs-check caller**: none.
- [ ] **Public user guides**: none exist.

### Security testing

- [ ] **gitleaks on PR and push**: PR only.
- [ ] **DAST baseline**: no caller (no published site).
