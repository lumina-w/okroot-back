# Roadmap

Pending work on the `docs/` component. Each item says what is missing and who it depends on; a closed item is deleted (its history stays in git and the pull requests).

## Docs site

- [ ] **Publish `docs.okroot.co`**: the site does not exist and does not respond; repo-sync lists it as missing in drift issue lumina-w/engineering-standards#58 (`rules/environments.json` docs `prod: null`). Missing: the site itself (an Astro + Starlight project in this folder that joins the pnpm workspace and a `docs / verify` CI job), a Vercel project with Root Directory `docs` and Ignored Build Step `npx turbo-ignore`, the project domain and the Cloudflare DNS record. Depends on: the owner for Vercel and DNS.
