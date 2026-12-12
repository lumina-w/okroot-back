# @okroot/ui

The okroot design system: React components (atoms, molecules, organisms) and
the Tailwind v4 theme (tokens, keyframes, base styles and utilities). It lives
in this monorepo, is versioned on its own (`ui-vX.Y.Z` tags, `ui/CHANGELOG.md`)
and is never published to a registry.

## Using it

`web` depends on it as `"@okroot/ui": "workspace:^1.0.0-rc.0"` and builds it
from source; there is no build step here.

```ts
import { Button, Sheet } from "@okroot/ui";
```

```css
@import "tailwindcss";
@import "@okroot/ui/theme.css";
@source "../../../ui/src"; /* allow-parent-path: Tailwind @source only takes a path relative to the importing CSS file */
```

The theme does not declare `@font-face`: the app that imports it serves the
font files and declares them (see `web/src/styles/globals.css`). Components
that depend on routing, app state or domain types stay in `web/src/shared/ui`.

## Commands

Run from the repository root:

| Command | What it does |
| --- | --- |
| `pnpm --filter @okroot/ui run lint` | ESLint over `src/` |
| `pnpm --filter @okroot/ui run typecheck` | TypeScript, no emit |
| `pnpm --filter @okroot/ui run test` | Vitest (happy-dom) |
| `pnpm dev --filter=@okroot/ui` | Storybook at http://localhost:6016 |
| `pnpm --filter @okroot/ui run storybook:build` | Static Storybook in `ui/storybook-static/` |
| `pnpm --filter @okroot/ui run test:a11y` | WCAG 2.2 AA audit (Playwright + axe) of every story in the built Storybook; run `storybook:build` first |

Every exported component has a story next to it (`*.stories.tsx`), with the a11y
addon on. A story whose id ends in `--open` opens its sheet, modal or menu in a
`play` function, and the audit then also checks that portal. Storybook loads Tailwind and the theme through `src/styles/storybook.css`;
the app fonts are not loaded, so text falls back to the system font.
