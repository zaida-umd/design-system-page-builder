# Evaluate a Page Design

Review a proposed page plan for design problems **before any HTML is written**. Catch design mistakes — not enforce hard rules (those live in `RULES.md` and are checked by the build commands).

## Input

The page concept is: `$ARGUMENTS`

If no concept is provided, ask the user to describe the page they want to build.

---

## Step 1 — Read context files

1. Read `registry/registry-index.json` — category map and `lookup_by_tag`. Then read the category files relevant to the page's content types (typically heroes, cards, content; add feeds/carousel/quote/etc. as needed).
2. Read `RULES.md` — full file. The hard layout/spacing/component rules are checked here, not in this command.
3. Read `LAYOUT-PATTERNS.md` for HTML pattern recipes (rich text, grids, dark sections, masonry).
4. Read the short checklist at the top of `COMMON-MISTAKES.md`. It lists the mistakes most often seen on live DS sites; run the plan against it as well as the checks below.
5. **Find the guidance level** (`CLAUDE.md`, "Guidance levels"): look for a `## Guidance level` section in the `CLAUDE.md` of the repo the page belongs to. `umd-web-services` or `advisory`; if none is found, `advisory`. State the level at the top of the review.
6. If a specific page URL is mentioned, fetch it to understand the content. Use it for **content and structure only**. Never copy its markup or attributes: live UMD pages carry legacy attributes and hand-built mistakes (`COMMON-MISTAKES.md` 2.1).

---

## Step 2 — Propose a component plan

For each section of the page, state:
- The component name (exact tag from the registry)
- Why this component fits the content better than alternatives
- What variant/attributes you'll use (theme, display mode, layout position)
- What content goes in each slot

Format:

```
### Section [N]: [Component tag]
- **Why this component:** ...
- **Attributes:** data-theme="...", data-display="...", etc.
- **Slots:** slot="headline" → ..., slot="text" → ..., etc.
- **Alternatives considered:** [tag] — rejected because ...
```

---

## Step 3 — Design checks

Walk the plan against these design-judgment checks. Each is a *mistake to catch*, not a score. Hard mechanical rules (theme cascade, slot names, spacing classes, full-bleed wrappers) are enforced by `RULES.md` — do not restate them here.

**Every check in this step is a house practice** unless it names a Defect (renders wrong or fails silently) or an Accessibility failure. At `umd-web-services` level, a house finding is an issue. At `advisory` level it is a suggestion: it goes under **Suggestions** in the output, is worded as a suggestion (what to change, why, what the reader gains; no "violation" or rule numbers as the reason), and never changes the verdict. Content and decisions the author supplied are kept at `advisory` level, however the check reads.

### Layout rhythm and variety

- **Card-layout variety across multiple card sections.** When a page has more than one card-based section, do not use the same card type for all of them. Mix `umd-element-card` (standard), `umd-element-card-overlay type="image"`, `umd-element-card-overlay` (no image, link-style), `umd-element-card-icon`, and masonry grids so each section reads as visually distinct. Two consecutive sections of standard cards is the most common offender — convert one to image-overlay or masonry. If the page already has imageless overlay cards, prefer image-overlay (not another standard set) for the next card section.
- **Card-grid budget.** Well-built pages carry only **1–2 true card-grid sections** and never repeat the same card treatment twice — variety comes from rotating the component type (overlay / icon / aligned standard / carousel-wrapped) *and* the grid shape (2-up, 3-up, 4-up, masonry, no-gap). Flag a plan with 3+ card grids: convert the weakest to a list treatment (next check), a pathway, or cut it.
- **Card vs list — when a grid is the wrong shape.** Cards are for scannable, parallel content where each item has a strong image and short copy. Switch to a **list treatment** — `umd-element-card data-display="list"` stacked rows (optionally inside sticky-columns), an accordion stack, or rich-text columns/tables — when any of these hold. No fixed item count; judge by image strength and copy density:
  - **Photography is uncompelling, secondary, or unavailable.** Don't force weak or utility-grade images into a grid; a list de-emphasizes them (or drops them entirely via accordion/rich text).
  - **The page has already spent its card budget.** If earlier sections used the card treatments, render the next collection as a list rather than a third grid.
  - **The page needs white space.** A list with one featured item (or a plain stacked list) reads calmer than another wall of tiles — use it deliberately to lower density.
  - **The content is procedural or reference material** — deadlines, steps, rosters, resource links. These want rich-text columns, a table, or accordions, not cards.
- **Duplicate card-overlay CTA rows.** When `umd-element-card-overlay` is used to replace a row of standalone CTAs or navigation links — no images, no body copy in the original — and that pattern appears twice on the page, flag it as repetitive. Differentiate the secondary set by converting to `umd-element-card-icon`. Use `icon-link.svg` for internal links, `icon-new-window.svg` for external; use `-dark` icon variants on `data-theme="dark"` cards. Reserve `umd-element-card-overlay` for the set where the content is richer or more featured.
- **Standalone link rows → card-overlay.** If a section contains only 2–4 standalone navigation links with no supporting body copy, use `umd-element-card-overlay` (no image, with `slot="cta-icon"`) in a grid instead of secondary CTAs in `umd-layout-grid-inline-tablet-rows`. See `LAYOUT-PATTERNS.md` "Link Cards Grid" section.
- **Item count vs. column count — a soft rule.** Check that a grid's item count fills its columns: 5 tiles in a 3-up grid leaves a 3 + 2 row with a hole at the end, and 7 in a 4-up does the same. Usually the fix is the count (cut or merge an item), the grid (4 tiles → 2-up or 4-up), or a layout built for odd counts (masonry, a feature grid with a span-2 lead). This is a prompt to look, not an error: breaking the grid is fine when the plan does it on purpose — for example, a closing row of action tiles that replaces the visual footer, following the source site's treatment. Flag the uneven row only when nothing in the plan explains it.
- **Button walls.** Flag any group of more than 3 buttons, or more than one primary button in a group. A long row of buttons is a list of links that needs a home: link cards, rich-text link columns, or the main navigation. Seen on 4 of 22 Drupal home pages (up to 11 in one row). See `COMMON-MISTAKES.md` 1.2.
- **Pathway runs.** Flag more than 2 consecutive pathways. Parallel items belong in a grid, news in a feed or list, and a pathway should feature one thing. Seen on 6 of 22 Drupal home pages (up to 9 in a row). See `COMMON-MISTAKES.md` 1.3.
- **Section rhythm.** A landing page should rotate through full-bleed, narrow, wide treatments. Penalize three consecutive sections that share the same width and treatment.
- **Palate cleansers between heavy bands.** Flag any two adjacent *heavy* sections — dark bands, dense card grids, long pathway runs — with no low-density break between them. The fixes, all proven in real projects: a standalone `umd-element-quote` (locked to `umd-layout-space-horizontal-normal`), a 3-up imageless stat row, a full-bleed `umd-layout-image-expand` + featured quote as a mid-page reset, or a whitespace intro (eyebrow + rich text in a narrow lock). Quotes and stats are not filler — they are the breathing room that makes the heavy sections land.

### One layout, one voice

- **Commit to one layout.** A page is a landing page or an interior page, top to bottom. Flag an interior hero (`umd-element-hero-minimal`) set over landing locks, landing spacing and landing-only components (section intros, pathways, sticky columns), or a landing hero over an interior column. The landing pages are the pages the main nav's section links point to (`RULES.md §21`); they take the landing layout throughout, with a dark stacked hero with no image when there is no photography (`RULES.md §22`). Pages below them take the minimal hero and an interior column. Flag a page whose template doesn't match its place in the nav, unless the plan names it as an exception and says why. Seen on ClarkNet, whose section template pairs `hero-minimal` with landing parts.
- **No dark card carousel right under a dark hero.** `umd-element-carousel-cards` paints a dark textured surface; with only a breadcrumb between it and a dark hero, the two read as one heavy block. Flag it, and use the thumbnail carousel (light) with a section intro above it, or move the carousel further down the page (`RULES.md §27`). The thumbnail carousel works without images.
- **People cards with no portraits.** `umd-element-person` in its default block display draws a stock silhouette when it has no `image` slot. A small featured set (leadership) keeps block cards in the bordered person grid; note that portraits are wanted. Flag a long list of block cards without images: use `data-display="tabular"` rows, as direct siblings with no grid wrapper (`RULES.md §43`).
- **One heading style per page.** List the section headings and the component that sets each one. Flag a page whose headings come in three or more treatments (a bare `umd-sans-largest` h2 next to section intros next to a rich-text label). A heading that only labels a grid takes either `umd-element-section-intro-wide`, for a prominent grid such as leadership, or the quiet 22px all-caps h2 (`umd-sans-larger-bold text-black`, `text-transform: uppercase`) for a secondary one; the wide intro's 48px gap to the grid goes on a wrapper `<div class="umd-layout-space-vertical-landing-child">` (`RULES.md §12`). A heading with an intro sentence keeps `umd-element-section-intro`; a heading with intro text over a long list goes in sticky columns (`RULES.md §20`).
- **An accordion stack with intro text.** A section intro centred over a full-width stack of accordions puts the context out of view as soon as the reader opens a step. On a landing page, put the heading and intro in the sticky column and the accordions in the static column. On an interior page, sticky columns aren't available: use a plain heading and a sentence of rich text above the accordions, in the content column. A stack with no heading of its own joins the rich-text column above it on an interior page (`RULES.md §32`); on a landing page it takes the 992px `umd-layout-space-horizontal-small` lock, centred, like every accordion stack outside sticky columns. A people list (tabular `umd-element-person` rows) with a heading follows the same rule as an accordion stack.

### Dark theming and visual weight

- **Dark theme overuse — judgment, not a count.** Dark sections near the top of a landing page are intentional and correct. A dark hero (overlay, standard/background, or stacked) naturally leads into one or two dark sections below it to maintain visual weight. Do not penalize this. Penalize dark theming that continues into the lower half of the page on content-heavy sections (events lists, news feeds, program grids) where scannability matters. If a section's primary purpose is content scanning, prefer light background + watermark. The test: dark sections should feel like a bold, purposeful band — not the default that every section defaults to.
- **Adjacent dark sections — gap rule.** See `RULES.md §19` for the mechanical rule (omit `umd-layout-vertical-landing` from the preceding dark section). The design check: if you are about to chain three or more dark sections together, ask whether a light section between them would improve scannability — chaining dark beyond two sections almost always reads as monotonous. If you keep them, the gap must be eliminated; if you can't eliminate the gap (because the design needs spacing), switch the second section to light.

### Section intros — visual enrichment

- **Watermarks — restrained accent, not a default.** A watermark word is a decorative accent for **at most one section per page** — the single most featured band — not a standard enrichment for every `section-intro-wide`. Real project pages use zero or one watermark; flag a plan with two or more, and never place watermarked intros adjacent. When one is warranted, split the section label: short topical title in `slot="headline"`, plus `<div class="umd-watermark" aria-hidden="true"><span>[WORD]</span></div>` as the first child of the containing horizontal-space div (e.g. headline "UMD INFO", watermark "News"). Default for everything else: no watermark.
- **Separator off by default.** `umd-element-section-intro` supports `include-separator`, a decorative red vertical line above the headline. Don't add it. Where the source design already has one, it can stay on a section intro that stands alone (a closing call to action on a dark band) or on a home page; take it off an intro that sits over content (cards, a carousel, a list). How far to go is a site-level call: an informational site (an intranet, a resource hub) doesn't call for the flourish. A plain section intro is the default, not a missed enrichment.
- **Intros are optional — image-led card sections can open cold.** Not every section needs a section-intro. On production umd.edu pages, strong card sections (a feature grid right after the hero, a masonry grid) open with no heading at all — the imagery carries the section. Flag a plan that reflexively caps every section with an intro; reserve intros for sections whose content needs framing (feeds, carousels, mixed content), and let self-explanatory card grids breathe without one.

### Component-context judgment

- **`umd-layout-image-expand` background context.** Wrap in a dark section (`background:#000` or `umd-layout-background-full-dark`) only when image-expand sits between other dark sections. On a predominantly light page, the built-in dark overlay is sufficient — adding a dark wrapper creates an isolated dark island. (For text-color rules inside the content slot, see `RULES.md §17`.)
- **`umd-layout-image-expand` content shape.** The plan must specify the content slot as the canonical shape in `RULES.md §17`, not leave it to be composed at build time: `block max-w-[480px] w-full mr-auto` (or `ml-auto`) on `div[slot="content"]`, and a heading carrying `umd-text-line-adjustent` — the red line — unless the slot holds a transparent quote instead. Flag `max-w-[800px]` (the interior content-column width; reads as too wide on the image) and a heading with no red line. A long sentence set in `umd-sans-largest-uppercase` at 480px wraps to many lines — flag it and suggest a shorter headline with the rest moved to `umd-text-rich-advanced-dark` body copy.
- **Hero variant fit.** `data-display="standard"` is the default. `data-display="overlay"` is a specific design choice for a composited overlay panel — flag it if it's been chosen by default rather than for the overlay effect. (See `RULES.md §22`.)
- **Hero size: home vs landing.** A full-height standard hero belongs on the site home page only. On any other landing (department, program, sub-section), use `data-layout-height="small"` — a full-height hero on a non-home landing reads as a homepage and over-emphasizes the section. Flag full-height heroes on non-home landings.
- **Hero variant by page role, not just height.** `umd-element-hero-minimal` is built for interior pages and section headers; a home page that opens on it reads as a subpage. Home pages take the background hero (`umd-element-hero data-display="standard"`) — full height when the imagery earns it, `data-layout-height="small"` when there is only one usable image. Flag `hero-minimal` on any home page.
- **Hero text alignment continuity.** When the element directly below the hero is centered (a `umd-element-section-intro`, which is always centered), the hero should also be centered (`data-layout-text="center"`). Mismatched alignment between hero and the section directly under it reads as accidentally inconsistent. Flag a left-aligned hero followed immediately by a centered section-intro (or vice versa).
- **Standard hero theme follows its neighbour.** On `umd-element-hero data-display="standard"`, `data-theme` only changes phones: dark puts the headline in white on a black block below the photo, light puts it in black on the page background. Tablet and up are identical. So pick the theme by the section directly below: dark when that section is a dark band (the black carries on into it), light when it is light (a dark hero there leaves an isolated black block on phones). This is a house opinion, not a hard rule — flag a mismatch and let the author decide.
- **Hero stuffing — pull body copy into a section-intro.** Flag heroes that try to carry: a multi-line subhead in `slot="text"`, hierarchical text (separate title + body + tagline), or more than 2 CTAs in `slot="actions"`. Move the body copy and CTA row into a `umd-element-section-intro` directly below the hero. Hero keeps the page title (and at most one primary CTA). See `RULES.md §22` and `LAYOUT-PATTERNS.md` "Hero + section-intro split".
- **Hero eyebrow as org chart.** Flag a hero eyebrow that names the parent unit or institution ("Division of Student Affairs", "University of Maryland"). The header logo already says it. Leave the eyebrow empty or use a short category (`RULES.md §13`). Seen on 12 of 22 Drupal home pages. See `COMMON-MISTAKES.md` 1.1.
- **Overlay-card height — `size-large`.** A **feature** overlay card (the span-2 card in a feature grid, the card in a sticky column, a lone overlay leading its section) **always** gets `class="size-large"`. Flag any feature without it as an error (`RULES.md` "A feature overlay card always gets `.size-large`"). Beyond features: when `umd-element-card-overlay type="image"` cards are the primary visual of a section (e.g. a 2-up principles grid), add `class="size-large"` so the image gets vertical room (min-height 320 → 560px, shipped upstream — no per-page CSS). Flag primary overlay-card grids left at default height where the image crops too tight; skip it for compact card rows, and never combine it with masonry. See `LAYOUT-PATTERNS.md` "Overlay-Card Grids".
- **Grid gap vs. no-gap.** No-gap grids (`umd-layout-grid-columns-*`) read as one continuous photo mosaic; gapped grids (`umd-layout-grid-gap-*`, 32px) read as discrete tiles. Choose no-gap for edge-to-edge image-overlay walls, gapped for separated or standard cards. Never hand-roll a no-gap grid class — the upstream `umd-layout-grid-columns-*` already exist. See `LAYOUT-PATTERNS.md` "Overlay-Card Grids".
- **Card content stays in its card — unless the list earns its own section.** When a card carries a short link list (3–5 items) plus its intro sentence, lift the list out into rich-text columns and the row splits into two unrelated patterns for no gain. Keep it in the card. The judgment flips when the list is genuinely long, or when the content designs better as its own thing — a 12-item resource index, a set that wants grouping headers or two columns of its own. Then rich text or an accordion is the better home and the card was the wrong container. The mistake to catch is **assuming** either direction: decomposing a short list because rich text feels tidier, or cramming a long one into a card because it started there.
- **Do not restate what embedded media already displays.** A YouTube embed renders its own title bar; a poster frame usually carries a title too. A heading directly above one repeats the same words a few pixels apart. Let the media speak, or replace the heading with framing the media does not provide.
- **Legibility inside a themed component, not just across the page.** Dark-theme guidance above is about how much dark a page carries. This is narrower: check that a themed variant is actually readable. `umd-element-stat data-display="block" data-theme="dark"` renders its label text unreadably; imageless overlay cards on a light band are fine because the card supplies its own dark face. When a component offers a themed card variant, look at the label and body colours it produces before choosing it — the number or headline usually survives the theme while the supporting text does not.
- **Feeds for time-sensitive, hand-authored for evergreen.** Use feed components (`umd-feed-news`, `umd-feed-events-list`) only for content that genuinely updates (news, events) — and hand-authored components (cards, carousels, pathways) for evergreen content, even when a feed *could* render it. A feed of static content goes stale-looking; hand-authored "latest news" goes stale in fact. Flag the mismatch in either direction. (Feeds also require a server context — CORS blocks them on localhost.)
- **Extend rather than force-fit.** When content genuinely has no DS component (a Venn diagram, a filterable timeline, chart infographics), flag any plan that bends a DS component far outside its intent. The right move is a purpose-built light-DOM component — documented in `OVERRIDES.md` — after first checking `OVERRIDES.md` for an existing page-built class that already solves it. A contorted DS component reads worse than an honest custom one.

### Accessibility of the composition

- **Heading outline.** Check the plan's heading levels: one `h1` (hero headline), `h2` for sections, `h3` for item titles inside a section. Flag card or pathway titles at the same level as their section heading, dates or labels set as headings for size, skipped levels, and empty headings. See `COMMON-MISTAKES.md` 1.10.
- **Words in images.** Flag images that carry text, logos used as social links, QR codes, and line icons scaled up as card photos. Put the words in live text. See `COMMON-MISTAKES.md` 1.7.
- **Link text.** Flag "Click here", and repeated "Learn more" labels on one page. See `COMMON-MISTAKES.md` 1.11.

### Source copy

- **Clean up casing the content manager didn't mean.** When rebuilding a page from a live site, read the copy, not only the components. CMS copy often carries accidental casing — a label with some words in all caps and others in title case ("Courses in innovation LIKE CREATIVITY, ENTREPRENEURIAL MINDSET… And Design thinking"). The tell is a source site that renders that text in all caps anyway (an uppercase style on stat labels or eyebrows): the content manager never saw their casing, so it was never checked. Normalize it to the component's expected case — sentence case for labels and body copy — and list each fix in the review so the author can confirm it.

### Dark theme — when to use it (positive triggers)

Beyond avoiding overuse (above), use a dark section deliberately when:

- **Connecting a dark hero to the section right under it.** Especially on the home page, a dark hero followed by a dark section feels like one continuous brand band — intentional and correct.
- **Calling attention to a single section.** One dark band on an otherwise light page acts as a visual exclamation point for the section's content.
- **Highlighting video content — when the page needs the dark.** Video posters and players read well against dark surrounds, but a video does not need a dark band by default; a light section is fine. Put it in one when the page has little other full-bleed dark around it, so the video band doubles as the page's single dark exclamation point. When the page already carries dark bands nearby, leave the video light rather than adding another.
- **Breaking up a long page.** When a landing has many light sections in a row, a single dark band mid-page resets the rhythm.

Avoid dark theme as a *default* for weighty sections (stats, large card grids) on non-home landings — it stacks visual weight without serving any of the triggers above. The user feedback that drove this rule: "This isn't a home page so we don't need that weighted top section."

**Dark inside components — the band-free alternative.** A page can carry full brand weight with **zero dark bands**: a dark hero, dark-themed card faces (`umd-element-card-overlay data-theme="dark"`) on light sections, and the dark visual footer (umd.edu/academics does exactly this). When a plan wants dark presence but its content sections are all scannable, prefer dark *components on light backgrounds* over `umd-layout-background-full-dark` wrappers. Conversely, when full-bleed dark bands are used, keep them as **one contiguous block** (hero flowing through the first sections, as on umd.edu/art) rather than alternating dark/light stripes down the page.

---

## Step 4 — Component-specific risks

Any component-specific rule that fails silently or produces broken output is a hard rule and lives in `RULES.md`. When the plan includes one of these, link to the rule rather than restating it:

- `umd-element-stat` slot names — `RULES.md §11`
- `umd-element-event` `display` vs `data-display` — `RULES.md §26`
- `umd-element-quote data-display="featured"` actions slot wrapper — `RULES.md §28`
- `umd-element-card-overlay type="image"` requirement for image backgrounds — `RULES.md §16`
- `umd-layout-image-expand` content-slot shape (480px cap, `umd-text-line-adjustent` red line), text color and quote transparency — `RULES.md §17`
- Rich-text eyebrow/header color — the `umd-sans-*` classes set no color, so a header inherits the DS `#454545` gray and reads muddy, not black. Needs `text-black` (light) / `text-white` (dark) — `RULES.md §18`
- Footer visual variant non-empty `alt` — `RULES.md §29`
- Standard card `data-visual-image-aligned="true"` default — `RULES.md §30`
- Section-intro + masonry compensation CSS — `LAYOUT-PATTERNS.md` "Masonry compensation rule"

Flag any others you spot during planning that aren't yet documented — those are candidates for promotion into `RULES.md`.

---

## Step 5 — Output

Produce a brief in this format:

```
## Design Review: [Page Title]
**Date:** [today's date]
**Guidance level:** umd-web-services | advisory

### Component Plan
[Section-by-section plan from Step 2]

### Design Checks
[Issues caught from Step 3 — or "no issues" if clean. Be specific: name the section, the problem, and the fix. Label each Defect, Accessibility or House practice. At `advisory` level, list only Defect and Accessibility findings here.]

### Suggestions
[`advisory` level only: the house-practice findings, each as what to change, why, and what the reader gains. Omit this section at `umd-web-services` level.]

### Component-specific risks
[Bulleted list from Step 4 of rules that apply to chosen components]

### Recommendation
[PROCEED — plan is sound] OR [REVISE — see issues above]
At `advisory` level, only Defect and Accessibility issues can make it REVISE. Suggestions never do.
```

No score. The recommendation is binary: either the plan has design issues that need fixing, or it doesn't.

---

## Usage

```
/evaluate-design A landing page for UMD's College of Engineering featuring research highlights, faculty spotlights, and an application CTA
```
