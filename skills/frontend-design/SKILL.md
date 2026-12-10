---
name: frontend-design
description: "Create or reshape King Prawn visuals: deliberate palette, Thai type and one-handed mobile layout by changing tokens.css, navTabs or MAP.md. Use for restyles, new-screen looks and UI direction."
license: "Adapted from Anthropic frontend-design (Apache-2.0); see Upstream attribution"
---

# Frontend Design — King Prawn

Act as the design lead for one client: a Thai shrimp shop's working app.
Make deliberate, opinionated choices about palette, typography and layout
that could only belong to this shop — never a templated generic app.
Take aesthetic risk only where it serves the shop's daily work.

## Where it runs here

- King Prawn app source: VM `/srv/repos/hq/vm-hq-core` is the HQ repo; the
  app itself is VM `/srv/repos/king-prawn-app`. Builds/tests run on the
  DEVICE via `/var/minis/shared/tools/bin/kp-build`; canonical files and
  deploy live on the VM.
- The visual layer was separated 2026-12-10. Before designing, read on
  the VM: `packages/ui-kit/src/design/tokens.css` (ALL colours, radii,
  tap sizes, shadows — the single place for them),
  `packages/ui-kit/src/design/MAP.md` (plain-Thai change map),
  `apps/app-shell/src/navTabs.js` (bottom tabs),
  `apps/app-shell/src/App.jsx` (`SETTINGS_MENU`, the hamburger menu), and
  the target `apps/app-shell/src/sections/*.jsx`.
- NEVER edit system/function code for a visual change:
  `apps/app-shell/src/api/`, `lib/customerPrice.js`, `lib/voiceOrder.js`,
  `line-bridge/`, `firestore.rules`, `registry/`, `bin/`.
- No cloning/installing into `/var/minis/workspace`, no web editors,
  no npm installs to "try" a design.

## Ground it in the shrimp shop

Identify before designing: the subject (selling Thai shrimp — live/dead,
by weight and price, cash and LINE orders), the audience (the shopkeeper
and staff, wet hands, bright light, one thumb free), and the primary job
of the screen (ring up a sale, check stock, chase a debt, confirm an order).
Distinctive choices come from that world: market signage, weighing scales,
baskets, ice, price boards. Real Thai content throughout — never lorem ipsum
on a selling screen.

Mobile-first, one-handed use is a hard constraint, not a layout nicety:

- Primary action sits in the thumb zone (bottom half); bottom tabs stay
  the four `NAV_TABS` unless the brief says otherwise.
- Touch targets at least `--kp-tap` (48px). Nothing important on hover —
  there is no hover on a phone. Focus-visible and active states do the work.
- Thai text: generous line-height, no all-caps tricks (meaningless in Thai),
  no letter-spacing games on Thai glyphs; keep numerals/prices scannable.
- One screen = one job. Density is fine where the work needs it (stock,
  billing); decoration that competes with prices and buttons is cut.

## Change tokens, not files

Do NOT invent a new CSS file, a new theme system or per-screen colour
constants. Change the existing homes:

| Want | Edit (app repo, on VM) |
|---|---|
| Colour, radius, tap size, shadow | `packages/ui-kit/src/design/tokens.css` — existing `--kp-*` vars only |
| Explain a visual change in plain Thai | `packages/ui-kit/src/design/MAP.md` (same change, same pass) |
| Bottom tab label/icon/order | `apps/app-shell/src/navTabs.js` (`NAV_TABS`) |
| Hamburger / settings sub-menu | `apps/app-shell/src/App.jsx` (`SETTINGS_MENU` only) |
| Words or layout of one screen | `apps/app-shell/src/sections/<screen>.jsx` |

Reuse the existing `--kp-*` token names. Adding a token is allowed only
when no existing token can carry the value — then name it `--kp-*`, add it
to `tokens.css` with a Thai comment, and document it in `MAP.md`.

## Process: plan, review, build, critique

Pass 1 — short design plan before any code:

- Colour: the 4–6 core hex values, named by their shop meaning
  (e.g. live-shrimp cyan, dead-shrimp/price orange), mapped to `--kp-*` vars.
- Type: the faces and roles already in the app; a clear type scale with
  intentional weights and Thai line-height.
- Layout: one-sentence concept per screen plus a rough ASCII wireframe;
  alignment stated explicitly.
- Principles: 2–3 rules that make this screen unmistakably this shop's.

Pass 2 — review the plan against generic defaults, and revise before
building. Flag and justify or drop these AI-default tells: warm-cream +
terracotta serif; near-black + one acid accent; broadsheet hairlines with
zero radius; identical rounded SaaS cards with one radius and one soft
shadow everywhere; ALL-CAPS eyebrows over every heading; `A · B · C` meta
strings; `→` glued to buttons; fade-slide-up on every section. Where the
radius/shadow hierarchy is flattened, restore hierarchy through the
existing `--kp-r-*` / `--kp-shadow*` tokens. If the brief explicitly asks
for one of these looks, the brief wins — say so in the plan.

While building, mind CSS specificity: avoid competing type/element
selectors cancelling each other's padding/margin. Spend boldness in one
place per screen; keep the rest quiet. Motion only when it answers an
action (opening, confirming, stock changing) and respect
`prefers-reduced-motion`. Structural devices (dividers, numbering) must
encode real information — numbered markers only for a real sequence.

Copy is design: plain Thai, user words not system words ("บันทึกการขาย",
not the API's name for it), active voice, a button keeps the same name
through its confirmation, errors say what to do next, empty screens
invite the next action.

## Finish with a real build (evidence, not assertion)

1. Edit only the files in the table above, on the VM in
   `/srv/repos/king-prawn-app`.
2. Build on the device: `/var/minis/shared/tools/bin/kp-build`
   (no `--pwa` claim under iSH unless it actually ran).
3. Report: files changed, token values changed (old → new), plain-Thai
   lines added to `MAP.md` if any, and the kp-build result line
   (git sha / app / dist) read from `logs/status/kp_build.jsonl`.
4. A build pass proves it compiles, not that it looks right. Do not claim
   a visual/browser check unless a screenshot tool actually ran — that
   verification is separate (`web-design-guidelines` audits code;
   screenshots are their own step).

## Upstream attribution

Adapted and condensed from Anthropic's `frontend-design` skill
(github.com/anthropics/skills, `skills/frontend-design/SKILL.md`,
Apache License 2.0). Generic web-artifact/landing-page material was
stripped; the planning discipline, anti-default calibration and
copy-as-design guidance were kept and re-grounded above. Preserve this
notice in any copy of this skill.
