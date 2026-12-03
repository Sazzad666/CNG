---
name: awesome-design-md
description: Library of 134 ready-made DESIGN.md design systems (colors, type scale, radii, spacing, components) analysed from real sites such as Airbnb, Apple, Stripe, Linear, Vercel and Notion. Use when the user wants a page or app to "look like <brand>", needs a starting design system or a DESIGN.md for the project, or wants to compare visual styles.
---

# Awesome DESIGN.md

Source: VoltAgent/awesome-design-md (commit dd50aa8, MIT, see LICENSE).

Each file in `references/<site>.md` is one DESIGN.md: YAML tokens up top, then prose rules for layout, components and tone.

## How to use

1. List what is available: `ls references/` (file name = site, e.g. `stripe.md`, `linear.app.md`).
2. Read only the one or two files the request needs. They are ~30 KB each, so never load them all.
3. To adopt one, copy it to the project root as `DESIGN.md` (or merge its tokens into the project's existing design system) and build UI that follows its tokens and rules.
4. Use these as inspiration for style, not to impersonate the brand: don't copy logos, brand names, or trademarked fonts into the user's product, and swap brand colours for the project's own when the page represents a different company.
