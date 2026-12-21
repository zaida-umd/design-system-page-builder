# UMD Page Builder — Rules

Verified against `@universityofmaryland/web-components-library@2.2.0`.  
Source: NPM package analysis + `beta.umd-staging.com` inspection.

---

## 1. Required files — every page needs both

Every standalone UMD HTML page must load these two files in `<head>`:

```html
<!-- CORRECT order: critical CSS first, then cdn.js -->
<style>
  /* contents of styles/critical.css inlined here */
</style>
<script src="https://unpkg.com/@universityofmaryland/web-components-library@2.2.0/dist/cdn.js"></script>
```

The canonical CSS is in **`styles/critical.css`** — the single source of truth. `TEMPLATE.html` inlines it verbatim. When updating CSS rules, edit `styles/critical.css` first, then copy changes to `TEMPLATE.html`.

**Critical:** the CSS rules must be parsed before `cdn.js` runs and registers the custom elements. If `cdn.js` loads first, elements upgrade before `:defined` rules exist and `container-type` never gets set. Always inline the critical CSS as a `<style>` block (not a `<link>`) when serving standalone HTML files — a `<link>` to a relative path will fail if the file is opened directly from disk.
- All two-column layouts (pathway standard/overlay/sticky, card grids, etc.) collapse to stacked. Only `data-display="hero"` pathway variants are immune — they use padding-based internal layout rather than container queries.
- Body copy (`p`, `li`) falls back to the browser default sans-serif instead of Interstate.

`styles/critical.css` provides component registration, fonts, vertical/horizontal spacing, watermark, layout patterns, typography, rich text, interior page layout, and utility classes. See REQUIRED-CSS.md for explanations of what each section does and why it's needed.

---

## 2. Interstate font

Interstate is a **licensed typeface**, but you do not need to self-host it. `TEMPLATE.html`'s `<head>` links the published `@font-face` bundle (`web-styles-library`'s `css/font-faces.min.css`) alongside the other stylesheet bundles. Copy the `<head>` block verbatim and Interstate renders.

Do not transcribe that URL here or into a page by hand — take it from `TEMPLATE.html`, which carries the current version pin. The pin moves with the submodule; see CLAUDE.md, "The stylesheet pin follows the submodule."

`styles/critical.css` only sets the font-family *stack*; it does not embed font data. If the `font-faces` link is missing or blocked, the stack falls back to `Helvetica, Arial, Verdana, sans-serif` — all layouts and sizing stay correct, only the typeface changes.

Font stacks (for reference):
```css
--umd-font-sans:     "Interstate", Helvetica, Arial, Verdana, sans-serif;
--umd-font-serif:    "Crimson Pro", Georgia, serif;
--umd-font-campaign: "Barlow Condensed", Arial Narrow, sans-serif;
```

---

## 3. Page structure — required element order

```html
<!-- 1. Global university header — hardcoded, never modified -->
<umd-element-navigation-utility data-alert-off="true" role="navigation" aria-label="Utility navigation"></umd-element-navigation-utility>

<!-- 2. Site navigation header — configurable per department -->
<umd-element-navigation-header sticky>
  <a slot="logo" href="/">...</a>
  <nav slot="main-navigation">
    <umd-element-nav-item>
      <a slot="primary-link" href="/about">About</a>
    </umd-element-nav-item>
  </nav>
</umd-element-navigation-header>

<!-- 3. Page content -->
...

<!-- 4. Footer -->
<umd-element-footer>...</umd-element-footer>
```

`umd-element-navigation-utility` is the design system's only utility-bar tag. It renders the UMD flag and "A Top 20 Public Research University" band; `data-alert-off="true"` suppresses its alert strip. Hardcode it on every page. Never modify it.

---

## 4. Navigation header — slot structure

Nav items must be placed inside a `<nav slot="main-navigation">` wrapper, not slotted directly onto the header:

```html
<!-- ✓ Correct -->
<umd-element-navigation-header sticky>
  <a slot="logo" href="/">Logo</a>
  <nav slot="main-navigation">
    <umd-element-nav-item>
      <a slot="primary-link" href="/research">Research</a>
    </umd-element-nav-item>
    <umd-element-nav-item>
      <a slot="primary-link" href="/about">About</a>
    </umd-element-nav-item>
  </nav>
</umd-element-navigation-header>

<!-- ✗ Wrong — slot="nav-item-0" is not a valid slot -->
<umd-element-nav-item slot="nav-item-0">...</umd-element-nav-item>
```

`sticky` is a boolean attribute — use `sticky` not `sticky="true"`.

### Utility navigation slot — link styling is mandatory (recurring bug)

The `slot="utility-navigation"` content is styled almost entirely by light-DOM CSS, **not** the shadow DOM. The component's shadow only does `.element-header-utility-row ::slotted(*) { display:flex; justify-content:flex-end; gap:24px }` — and `::slotted()` reaches **only the direct slotted `<div>`, never its descendants**. Two things fail silently if you forget them:

1. **Links render browser-default blue + underlined** unless you set `color` and `text-decoration: none` on the `<a>`/`<button>` descendants. This is already in `styles/critical.css` §11 / `TEMPLATE.html` — so any page built from the template gets it. **Do not write a narrower scoped override that omits the color/decoration reset** (this is exactly how the bug keeps coming back).
2. **Items are spaced ~57px apart, not ~33px,** if you use the `.umd-shell-utility-item` separator pattern without killing the shadow's `gap:24px`. §11 handles this with `umd-element-navigation-header div[slot="utility-navigation"]:has(.umd-shell-utility-item) { gap: 0 }`. The `.umd-shell-utility-item` margins/border then provide the 16+1+16px separator.

### Two valid markup patterns — the `gap` reset applies to only one

**Shell pattern (canonical, matches umd.edu).** Plain `<div slot="utility-navigation">` → one `.umd-shell-utility-item` per link → `.umd-shell-utility-actions` → `<a class="umd-sans-smaller">`. For a dropdown item, use a `<button>` toggle + sibling `.umd-shell-utility-links[aria-hidden]` panel — see [LAYOUT-PATTERNS.md](LAYOUT-PATTERNS.md) for the full recipe + JS. Each item carries its own separator margins, so §11 zeroes the shadow gap. A utility dropdown also needs a counterpart in the hamburger drawer (same recipe), because the utility row is hidden on small screens.

**Flat-link pattern.** Plain `<a>` children directly in the slot (`<div slot="utility-navigation"><a>Visit</a><a>Connect</a></div>`) — simpler, and common when a site wants two or three bare links with no separators or dropdowns.

> **The `gap: 0` reset is gated on `:has(.umd-shell-utility-item)` for a reason — do not un-gate it.** Flat `<a>` children have no separator margins, so an unconditional reset collapses them into one run-on string of links with no space between them. Gated, the shadow's own `gap: 24px` survives and flat links space correctly with no project-level override.
>
> What flat-link projects **do** still need is link **colour and decoration**: §11's BASE layer styles `.umd-shell-utility-item a`, which does not match a bare `<a>`. Without it the links render browser-default blue and underlined (failure mode 1 above). Add:
>
> ```css
> umd-element-navigation-header div[slot="utility-navigation"] a {
>   color: #242424;
>   text-decoration: none;
> }
> ```
>
> This rule must load **after** the inlined critical block to win at equal specificity.

---

## 5. Pathway usage rules

### Background context is required for non-overlay variants

The standard pathway (`umd-element-pathway` with no `data-display`) renders a two-column layout where only the **text column** gets a theme background. The image column is always transparent. This means:

| Theme | Text column background | Image column background | Page context needed? |
|---|---|---|---|
| (none) | white | transparent | ⚠ Both float on white — broken |
| `dark` | black | transparent | ✓ Wrap in `background: #000` section |
| `maryland` | red (#e21833) | transparent | ✓ Wrap in `background: #000` section |
| `light` | ⚠ **none — silent no-op** | transparent | Do not use on standard pathway |

**Rule:** Standard pathway must only be used when a dark section wrapper (`background: #000` or similar) contains the entire component — so both columns sit within a contained dark field.

**A standard pathway is meant to carry an image.** Ask for one first. When a dark pathway has no image and none is coming, either *(House practice)*:

- **keep the pathway on a dark full-width band** (`section.umd-layout-background-full-dark`) when its eyebrow matters: the band hides the text column's unfilled edge; or
- **use a dark section intro on the band** (`umd-element-section-intro data-theme="dark"`) when it doesn't: with no image, a pathway is a headline, text and an action, which is what a section intro holds. The section intro has no eyebrow slot, so the eyebrow is dropped.

A Maryland (red) pathway with no image has no band that hides its column: use the overlay variant or a banner promo (`tools/data/ds-known-issues.json`, `pathway-standard-theme`).

**`data-theme="light"` is unimplemented on the standard pathway** in web-components-library through 1.19.5 — upstream `composite/pathway/standard.js` only paints dark/maryland text-column backgrounds, so a light standard pathway renders with no panel at all and fails silently. For a light pathway with the gray offset panel, use the overlay variant: `data-display="overlay" data-theme="light"` (self-contained — see below — and includes the scroll-driven panel entrance animation).

```html
<!-- ✓ Correct — dark theme inside dark section -->
<section style="background: #000;">
  <umd-element-pathway data-theme="dark">...</umd-element-pathway>
</section>

<!-- ✗ Wrong — text column floats on white page -->
<umd-element-pathway data-theme="dark">...</umd-element-pathway>
```

### Overlay pathway is self-contained

`data-display="overlay"` fills the full component width with the image as background. The text panel gets an opaque background from the theme. No wrapper needed.

Background panel color by theme:
- No theme → white panel
- `data-theme="white"` → white panel (explicit; use when the section background is dark and you want a white panel — visually identical to no-theme but communicates intent)
- `data-theme="dark"` → black panel (recommended for photography)
- `data-theme="maryland"` → red panel
- `data-theme="light"` → light gray panel

#### On overlay, `data-theme` also changes section height — it is not only a color

`composite/pathway/overlay.ts` gates the lock wrapper's padding on a theme being *recognized*, not on which theme it is:

```js
const isThemeApplied = props.isThemeDark || props.isThemeLight || props.isThemeMaryland;
// … @container (min-width: 800px)
...(isThemeApplied && { padding: `${token.spacing['6xl']} 0` })   // 6xl = 80px
```

So on `data-display="overlay"`, at container width ≥ 800px:

| Theme | Panel color | Lock-wrapper padding |
|---|---|---|
| No theme | white | none |
| `white` | white | **none** |
| `light` | light gray | **80px 0** |
| `dark` | black | 80px 0 |
| `maryland` | red | 80px 0 |

**Consequence:** swapping `light` ↔ `white` on an otherwise identical section changes its rendered height by 160px (measured: 918px → 758px). `white` is not a lighter-weight `light` — it is the no-padding branch. Pick between them on layout rhythm as well as color: if a section needs the extra breathing room, `light`/`dark`/`maryland` supply it; `white` and no-theme leave the panel tight to its content and need surrounding spacing utilities to compensate.

`white` is intentional, not a gap: it is the value for an overlay pathway that should sit **tight to its content** — a white panel without the extra 80px. Reach for it when the section background is dark and the surrounding rhythm already supplies the spacing.

It is implemented by *fall-through* rather than parsed — the component reads only `dark`/`light`/`maryland`, so `white` takes the default branch. Verified identical in 1.18.12, in **1.19.5** (the CDN version pages now load), and in upstream `main` — `pathway/` has zero diff across all three — and confirmed behaviorally against the live bundle on umd.edu. One practical consequence for authors: a misspelling renders identically to a correct value. `data-theme="whte"` produces the exact same panel as `data-theme="white"`, so a typo here is invisible on the page and can only be caught by reading the attribute. (The same is not true of `light`/`dark`/`maryland`, where a typo visibly drops the color *and* the 80px.)

Because that class of typo cannot be caught by eye, `tools/check-themes.py` checks `data-theme` values against `registry/` and is run by the build commands:

```bash
python3 tools/check-themes.py path/to/page.html
```

### `data-animation` semantics — never include the attribute valueless

Applies to `umd-element-pathway` and `umd-element-hero` (verified through 1.19.5). The attribute reader treats the animation as **ON by default when the attribute is absent**, and only the exact value `"true"` reads as true — so a **bare `data-animation` (no value) reads as false and silently DISABLES the entrance animation**:

```html
<!-- ✓ Animation on (default) -->
<umd-element-pathway data-display="overlay" data-theme="light">

<!-- ✓ Animation explicitly off -->
<umd-element-pathway data-display="overlay" data-theme="light" data-animation="false">

<!-- ✗ Looks like an opt-in, actually turns the animation OFF -->
<umd-element-pathway data-display="overlay" data-theme="light" data-animation>
```

`data-animation="true"` is valid but identical to omitting the attribute. (The stat component's `data-animation="offset"` is a different, enum-valued API — see the stat registry entry.)

### Hero pathway exception

`data-display="hero"` uses a padding-based internal two-column layout instead of container queries. It renders correctly even **without** `umd-critical.css` — this is why it was the only variant working before the critical CSS was identified.

### Summary

| Variant | Requires wrapper? | Requires critical CSS? |
|---|---|---|
| Standard (no data-display) | ✓ Dark section wrapper | ✓ |
| `data-display="overlay"` | No | ✓ |
| `data-display="hero"` | No | No (padding-based) |
| `data-display="sticky"` | No | ✓ |

### Pathway CTAs — slot, display, and count

CTAs belong **inside the pathway**, in `slot="actions"` — never as a sibling element rendered after the pathway. The pathway lays out actions as part of its text-column composition; siblings break the visual hierarchy and don't pick up the pathway's theme.

**Allowed `data-display` values:** `primary`, `secondary` (omit for default). **Do not use `data-display="outline"` in pathways.** The outline CTA is reserved for Maryland/red overlay variants and has a hard-coded shadow-DOM `max-width: 380px` that fights pathway layouts (see [OVERRIDES.md](OVERRIDES.md) — `.umd-action-outline-block` is the page-built workaround when an outline-style block is needed elsewhere).

**Maximum count:** **1 primary + up to 5 secondary** in a single pathway action slot. Beyond that, the action stack visually dominates the body copy.

**When approaching 5 secondaries** — switch to the shell utility-nav pattern (separator-divided links) instead of stacking five secondary CTA components. Use `.umd-shell-utility-item` / `.umd-shell-utility-actions` from `styles/critical.css` §11 (layer A — the unscoped base; see §4 for the nav-header utility slot):

```html
<umd-element-pathway>
  <img slot="image" src="…" alt="…" />
  <h2 slot="headline">Living-Learning Programs</h2>
  <div slot="text"><p>About half of UMD's first-year students join a living-learning program.</p></div>
  <div slot="actions">
    <!-- 1 primary -->
    <umd-element-call-to-action data-display="primary">
      <a href="/learn-more">Learn About Programs</a>
    </umd-element-call-to-action>
    <!-- Tertiary row — utility-nav-style separators instead of 5 stacked secondaries -->
    <div style="display:flex; flex-wrap:wrap; margin-top:16px;">
      <div class="umd-shell-utility-item">
        <div class="umd-shell-utility-actions"><a href="/honors">Honors</a></div>
      </div>
      <div class="umd-shell-utility-item">
        <div class="umd-shell-utility-actions"><a href="/scholars">Scholars</a></div>
      </div>
      <div class="umd-shell-utility-item">
        <div class="umd-shell-utility-actions"><a href="/global">Global Communities</a></div>
      </div>
      <div class="umd-shell-utility-item">
        <div class="umd-shell-utility-actions"><a href="/cs">CS Connect</a></div>
      </div>
      <div class="umd-shell-utility-item">
        <div class="umd-shell-utility-actions"><a href="/all">All LLPs</a></div>
      </div>
    </div>
  </div>
</umd-element-pathway>
```

The `.umd-shell-utility-item` selector is intentionally not scoped to the navigation header so it can be reused in pathway, banner-promo, and section-intro action slots.

### `umd-element-pathway-highlight` requires substantive text content

`umd-element-pathway-highlight` is a two-column component: a text column on the left and a pull-quote column on the right. The `text` slot must contain real, substantive body copy — not just a restatement of the quote. If the source content is only a quote with attribution and no accompanying text, use `umd-element-quote` instead.

```html
<!-- ✓ Correct — real body copy in text slot, quote supplements it -->
<umd-element-pathway-highlight>
  <h2 slot="headline">A Message from Our Board Chair</h2>
  <div slot="text">
    <p>Albert Carey has led the foundation for over a decade, guiding strategy and donor engagement across the university's most ambitious initiatives.</p>
  </div>
  <p slot="highlight">I invite you to support past, present and future Terps.</p>
  <p slot="highlight-attribution">— Albert P. Carey '74</p>
</umd-element-pathway-highlight>

<!-- ✗ Wrong — no real text, quote is the only content -->
<umd-element-pathway-highlight>
  <h2 slot="headline">Albert P. Carey '74</h2>
  <p slot="highlight">I invite you to support past, present and future Terps.</p>
  <p slot="highlight-attribution">— Albert P. Carey '74</p>
</umd-element-pathway-highlight>

<!-- ✓ Correct fallback — quote-only content belongs here -->
<umd-element-quote>
  <p slot="quote">I invite you to support past, present and future Terps.</p>
  <p slot="attribution">Albert P. Carey '74</p>
</umd-element-quote>
```

### Put `<p>` directly in `slot="text"` — no wrapper `<div>`

Any number of `<p>`s work as direct children of `slot="text"`. A `<div>` between the slot and the paragraphs collapses their line-height from 27px to 18px, with or without a class on it: the component's shadow CSS sets `div { line-height: 1 }`, and the paragraphs inherit that. Delete the wrapper. Removing only its class does not help. Measured on a dark pathway at components 2.0.0 and 2.1.0.

---

## 6. CTA button

`umd-element-call-to-action` wraps an `<a>` or `<button>`. The link must be a direct child:

```html
<umd-element-call-to-action data-display="primary">
  <a href="/apply">Apply Now</a>
</umd-element-call-to-action>
```

Valid `data-display` values: `primary`, `secondary`. Omit for default style.

---

## 7. Slots — general rules

- Slot content must be **direct children** of the component element, not nested wrappers (unless the slot description explicitly says to wrap).
- Use the correct element type per slot. Most headline slots expect heading elements (`h1`–`h6`). Most image slots expect `img` (not a `div` wrapping an `img`).
- The `logo` slot in headers and footers must be an `<a>` wrapping an `<img>` — not just an `<img>` or text.

### Slot content is CLONED into the shadow root by default — page CSS cannot reach it

This decides whether your CSS classes work at all, and it fails silently when
you get it wrong: the class simply does nothing, with no console error.

`createStyledSlotOrClone` (web-utilities-library) is what most slots go through:

```js
const elementRef = element.querySelector(`:scope > [slot=${slotRef}]`);
if (elementRef.hasAttribute('styled')) return createSlot(slotRef);  // real <slot>
const clonedElement = elementRef.cloneNode(true);                   // copied into shadow
```

Two ways a slot ends up as a **real `<slot>`**, leaving content in the light DOM
where CDN classes and page CSS apply normally:

1. **The component opts out.** Slots requested with `isDefaultStyling: false`
   always render a real `<slot>`. `umd-element-accordion-item`'s `slot="text"`
   is one — which is why `class="umd-sans-large"` on a paragraph inside it just
   works.
2. **The author opts out** by putting a bare `styled` attribute on the slotted
   element: `<div slot="text" styled>`. The component then emits a `<slot>` and
   applies none of its own typography — you own all of it.

Otherwise the content is **cloned into the shadow root**. Page CSS is out of
reach and the only way to style it is a shadow injection (see OVERRIDES.md).

**How to check, rather than guess:**

```js
el.shadowRoot.querySelector('slot[name="text"]')   // truthy → light DOM, page CSS works
                                                   // null   → cloned, needs injection
```

⚠️ **`styled` does not work on `umd-element-pathway`'s `slot="stats"`.** That
composite builds its wrapper with `statsWrapper.innerHTML = stats.innerHTML`,
and a `<slot>` element's `innerHTML` is empty — adding `styled` there makes the
entire stats block silently disappear. Style it with a shadow injection instead.

### Typography classes with viewport ramps inside container-scoped components

Type scale classes (`.umd-campaign-small`, `.umd-sans-medium`, …) step their
size on **viewport** media queries. Components that lay out with **container**
queries — pathway, sticky-columns, cards — can therefore be narrow on a wide
window, and the class jumps to its large size in a column that cannot hold it.
When restating a type class inside such a component, re-key its `@media` steps
to `@container`. Viewport `@media` rules do work unchanged inside a shadow root;
it is only the *breakpoint basis* that is wrong.

---

## 8. Registry is the source of truth

Do not re-derive known components from NPM source or Storybook. Use the registry JSON. The registry has been verified directly from NPM package source for version `1.19.5`. Only add new components to the registry after verification — never guess slots or attribute names.

---

## 9. Stats layout rules

### `slot="stat"` is hard-truncated to 6 characters — in every variant

`umd-element-stat` cuts its own value at six characters and renders the result
with no warning:

```ts
// packages/elements/source/atomic/text/stat.ts
statElement.textContent = rawText.slice(0, 6);
```

That call is **unconditional** — not gated on `data-visual-size`,
`data-display`, or `data-theme`, and no attribute turns it off. So:

| Value | Renders as |
|---|---|
| `72%` | `72%` |
| `$17,032` | `$17,03` |
| `$82,860` | `$82,86` |

This is worse than a layout bug: the page shows a **factually wrong number**,
looks entirely normal doing it, and logs nothing. A screenshot review will not
catch it either — `$17,03` reads as a plausible figure.

**If a value exceeds 6 characters, do not use this component.** Dropping a `$`
or a comma to fit changes what the number means. Mark it up directly with the
type scale instead:

```html
<!-- ✓ Accurate — 7-character value, no stat component -->
<div>
  <p class="umd-sans-extralarge-bold">$17,032</p>
  <p class="umd-sans-medium">average amount of aid received</p>
</div>
```

Verified against 1.19.5. Re-check if the cap is ever lifted upstream.

### Stat rows need a gapped grid — `umd-layout-grid-columns-*` is no-gap

`umd-layout-grid-columns-two/three/four` are **no-gap** grids. Stats placed in
one butt against each other and clip. Use the explicit gapped grid below, and
add `umd-layout-grid-child-fill-height` to each stat when using
`data-display="block"`.

### Large stats (data-visual-size="large") — max 4 per row

Large stats are wide enough that rows of more than 4 become cramped. The rules are:

| Count | Layout |
|---|---|
| 1–4 | Single grid row, `repeat(N, 1fr)` |
| 5 | Row of 3, then row of 2 centered beneath |
| 6 | Two rows of 3 |
| 7 | Row of 4, then row of 3 |
| 8 | Two rows of 4 |

For the 3+2 case (5 stats), center the second row by constraining its max-width:

```html
<!-- Row 1: 3 stats -->
<div style="display:grid; grid-template-columns:repeat(3,1fr); gap:48px 32px;">
  <umd-element-stat data-visual-size="large" data-decoration-line>...</umd-element-stat>
  <umd-element-stat data-visual-size="large" data-decoration-line>...</umd-element-stat>
  <umd-element-stat data-visual-size="large" data-decoration-line>...</umd-element-stat>
</div>
<!-- Row 2: 2 stats centered (max-width matches 2 of 3 columns) -->
<div style="display:grid; grid-template-columns:repeat(2,1fr); gap:48px 32px; max-width:calc(66.66% + 16px); margin:48px auto 0;">
  <umd-element-stat data-visual-size="large" data-decoration-line>...</umd-element-stat>
  <umd-element-stat data-visual-size="large" data-decoration-line>...</umd-element-stat>
</div>
```

Block stats (`data-display="block"`) follow the same row-count rule but use `umd-layout-grid-child-fill-height` on each stat for equal card heights.

---

## 10. Vertical spacing

The design system provides CSS utility classes for consistent spacing between sections and between items within sections. These classes must be applied in your own `<style>` block — they are not injected by `cdn.js`.

### Landing / full-width pages

**Between sections** — add `umd-layout-vertical-landing` to each `<section>`:

| Breakpoint | Spacing |
|---|---|
| Mobile (default) | 56px `margin-bottom` |
| Tablet (≥768px) | 80px |
| Desktop (≥1024px) | 120px |

**Between items within a section** — add `umd-layout-vertical-landing-child` to child containers:

| Breakpoint | Spacing |
|---|---|
| Mobile (default) | 32px `margin-bottom` |
| Tablet (≥768px) | 40px |
| Desktop (≥1024px) | 48px |

### Interior pages

**Page content area** — add `umd-layout-vertical-interior` for top/bottom page margins:

| Breakpoint | Spacing |
|---|---|
| Mobile + Tablet (default) | 56px `margin-bottom` |
| Desktop (≥1024px) | 80px |

**Between items within a section** — add `umd-layout-vertical-interior-child`:

| All breakpoints | 32px `margin-bottom` |
|---|---|

### CSS

These classes ship in the design system's `layout.min.css`, which every page links from unpkg — they are **not** in `styles/critical.css`. Do not go looking for them there, and do not hand-roll a local copy when one appears to be missing; check the linked bundle first.

### Usage pattern

```html
<!-- Landing page: each top-level section gets umd-layout-vertical-landing -->
<section class="umd-layout-vertical-landing" style="background:#000;">
  <umd-element-pathway data-theme="dark">...</umd-element-pathway>
</section>

<section class="umd-layout-vertical-landing">
  <div class="page-lock">
    <!-- section intro gets umd-layout-vertical-landing-child -->
    <umd-element-section-intro class="umd-layout-vertical-landing-child">...</umd-element-section-intro>
    <!-- card grid follows -->
    <div class="news-grid">...</div>
  </div>
</section>
```

### Section intro → content grid spacing (48px desktop)

A section intro or section header **always** needs `umd-layout-vertical-landing-child` between it and the content grid below it. This class delivers the standard child gap: 32px mobile → 40px tablet → **48px desktop**.

- For `umd-element-section-intro`: add the class directly to the element.
- For `umd-element-section-intro-wide`: wrap it in a `<div class="umd-layout-vertical-landing-child">` (do not add directly to the component — the wrapper approach avoids interfering with internal watermark positioning).

```html
<!-- section-intro: class directly on the element -->
<umd-element-section-intro class="umd-layout-vertical-landing-child">
  <h2 slot="headline">Our Programs</h2>
</umd-element-section-intro>
<div class="card-grid">...</div>

<!-- section-intro-wide: wrapper div carries the spacing class -->
<div class="umd-layout-vertical-landing-child">
  <umd-element-section-intro-wide>
    <h2 slot="headline">Latest News</h2>
  </umd-element-section-intro-wide>
</div>
<umd-feed-news data-token="..."></umd-feed-news>
```

This rule applies whether the content that follows is a card grid, a feed component (`umd-feed-news`, `umd-feed-news-list`, `umd-feed-news-featured`), CTA buttons, tabs, or any other content block.

**The intro and the component it introduces belong in the SAME `<section>`.** Splitting them into two sections is the common way this goes wrong: each `<section class="umd-layout-vertical-landing">` carries full *section* rhythm, so the heading ends up separated from its own content by the same gap used between unrelated sections. It reads as a stranded heading, and no amount of tuning the child class fixes it because the child class is not what is creating the gap.

```html
<!-- ✗ Wrong — two sections, so section rhythm lands between a heading and its content -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-larger">
    <umd-element-section-intro><h2 slot="headline">Information for...</h2></umd-element-section-intro>
  </div>
</section>
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-normal"><umd-element-tabs>…</umd-element-tabs></div>
</section>

<!-- ✓ Right — one section, one lock, child spacing between the two -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-small">
    <umd-element-section-intro class="umd-layout-vertical-landing-child">
      <h2 slot="headline">Information for...</h2>
    </umd-element-section-intro>
    <umd-element-tabs>…</umd-element-tabs>
  </div>
</section>
```

### Pick the section-intro variant to match the lock, not the page

`umd-element-section-intro` centres its text; `umd-element-section-intro-wide` left-aligns across a wide measure. Choose by the width of the content it sits above:

| Content below | Lock | Intro variant |
|---|---|---|
| Narrow / centred content — tabs, a quote, a constrained text block | `umd-layout-space-horizontal-small` or `-normal` | `umd-element-section-intro` |
| Staggered or masonry card layouts | `umd-layout-space-horizontal-normal` | `umd-element-section-intro` — **always the small one**, so the heading centres on the same narrower lock the cards use |
| Full-width card grids, feeds, sticky-columns | `umd-layout-space-horizontal-larger` | `umd-element-section-intro-wide` |

The failure mode is `-wide` over a narrower lock: the heading spans further than the content beneath it and stops reading as that content's heading.

### Note on pathway sections

Pathway and hero components manage their own internal spacing. When wrapping a pathway in a dark `<section>`, apply `umd-layout-vertical-landing` to the `<section>` element, not to the component itself. The section's `margin-bottom` creates the gap to the next section.

---

## 11. Stat component — slot="text" gotcha

The official documentation describes the descriptive label as the "default slot", implying children with no `slot` attribute. **This is wrong.** The component reads it as a named slot and bare unslotted children are silently ignored.

Always use `slot="text"` for the descriptive label:

```html
<!-- ✓ Correct -->
<umd-element-stat data-visual-size="large" data-decoration-line>
  <span slot="stat">600+</span>
  <div slot="text"><p>Doctoral degrees conferred annually</p></div>
</umd-element-stat>

<!-- ✗ Wrong — text silently dropped -->
<umd-element-stat data-visual-size="large" data-decoration-line>
  <span slot="stat">600+</span>
  <p>Doctoral degrees conferred annually</p>
</umd-element-stat>
```

All three slots:
- `slot="stat"` — the number/value (max 6 chars)
- `slot="text"` — the descriptive label (wrap in a `div`)
- `slot="sub-text"` — attribution/context

---

## 12. Horizontal spacing

The design system provides CSS utility classes for consistent horizontal padding and max-width constraints. These are layout "lock" classes — they center content and apply responsive side padding. They must be defined in your own `<style>` block and applied to host or wrapper elements.

Source: `@universityofmaryland/web-styles-library` → `layout/space/horizontal.js`  
Breakpoints: `tablet.min` = 768px, `highDef.min` = 1200px  
Padding scale: `spacing.md` (24px) → `spacing.2xl` (48px) → `spacing.4xl` (64px)

### Available classes

| Class | max-width | Use for |
|---|---|---|
| `umd-layout-space-horizontal-full` | 100% | Navigation header, full-bleed sections |
| `umd-layout-space-horizontal-larger` | 1600px | Wide landing page content |
| `umd-layout-space-horizontal-large` | 1400px | Standard landing page content |
| `umd-layout-space-horizontal-normal` | 1280px | Body content, interior pages |
| `umd-layout-space-horizontal-small` | 992px | Narrow content columns |
| `umd-layout-space-horizontal-smallest` | 800px | Article body, forms |

### CSS

All horizontal spacing rules are defined in `styles/critical.css` — section 4. They are already included in the TEMPLATE.html `<style>` block.

### Navigation header requires `umd-layout-space-horizontal-full`

The navigation header must carry this class on its host element so its internal lock spans the full viewport width with consistent side padding:

```html
<!-- ✓ Correct -->
<umd-element-navigation-header sticky class="umd-layout-space-horizontal-full">
  ...
</umd-element-navigation-header>

<!-- ✗ Wrong — header ignores page horizontal rhythm -->
<umd-element-navigation-header sticky>
  ...
</umd-element-navigation-header>
```

### Content grids and page-lock wrappers

For card grids and body content that should not span full viewport width, apply the appropriate class to a wrapper `<div>` rather than the component itself:

```html
<div class="umd-layout-space-horizontal-larger">
  <umd-element-section-intro-wide>...</umd-element-section-intro-wide>
  <div class="news-grid">
    <umd-element-card-overlay>...</umd-element-card-overlay>
    <umd-element-card-overlay>...</umd-element-card-overlay>
    <umd-element-card-overlay>...</umd-element-card-overlay>
  </div>
</div>
```

Pathway and hero components manage their own internal horizontal spacing — do not wrap them in a horizontal spacing class.

### Carousel and banner-promo — lock matrix

| Component | Wrap in lock? | Recommended lock |
|---|---|---|
| `umd-element-carousel-cards` | ✗ No | Component is full-bleed and provides its own black background + internal lock. Wrapping in a horizontal lock breaks the bleed. |
| `umd-element-carousel-thumbnail` | ✓ Yes | `umd-layout-space-horizontal-larger` (1600px) |
| `umd-element-carousel-image` / `-image-wide` / `-multiple-image` | ✓ Yes | `umd-layout-space-horizontal-larger` (1600px) |
| `umd-element-carousel` (standard) | ✓ Yes | `umd-layout-space-horizontal-larger` (1600px) |
| `umd-element-banner-promo` | ✓ Yes | `umd-layout-space-horizontal-larger` (1600px) |

```html
<!-- ✓ Card carousel — full-bleed, no wrapper -->
<section class="umd-layout-vertical-landing">
  <umd-element-carousel-cards>
    <h2 slot="headline">Resources</h2>
    <div slot="cards">…</div>
  </umd-element-carousel-cards>
</section>

<!-- ✓ Thumbnail carousel — wrapped in larger lock -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-larger">
    <umd-element-carousel-thumbnail>…</umd-element-carousel-thumbnail>
  </div>
</section>

<!-- ✓ Banner-promo — wrapped in larger lock -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-larger">
    <umd-element-banner-promo>…</umd-element-banner-promo>
  </div>
</section>
```

### Grid lock reference

| Grid / layout | Lock | Notes |
|---|---|---|
| `umd-layout-grid-masonry` | `umd-layout-space-horizontal-normal` (1280px) | Overlay cards or person bio, 2–4 items |
| `umd-layout-grid-offset-three` | `umd-layout-space-horizontal-larger` (1600px) | Block stats + card mix, 3 columns |
| `umd-layout-grid-border-four` / `-three` / `-two` | `umd-layout-space-horizontal-larger` (1600px) | Person cards directory grid |
| `umd-layout-grid-columns-four` | `umd-layout-space-horizontal-larger` (1600px) | Standard 4-column card grid |
| `umd-layout-grid-gap-two` | `umd-layout-space-horizontal-larger` (1600px) | 2-column content grid |
| `umd-layout-grid-gap-stacked` | `umd-layout-space-horizontal-larger` (1600px) | Single-column stacked list of cards or events (used inside sticky-columns static slot). Never around accordions (§32) or tabular person rows (§43), which space themselves |
| Card list / event list (standalone) | `umd-layout-space-horizontal-small` (992px) | See §33 |
| `umd-element-tabs` (landing page) | `umd-layout-space-horizontal-small` (992px) | Centred. See below |
| Card list / event list (inside sticky-columns) | `umd-layout-space-horizontal-larger` (1600px) via host | See §33 |

---

### Tabs on a landing page lock to `umd-layout-space-horizontal-small`

`umd-element-tabs` is not full-bleed and does not constrain itself. On a landing page, wrap it in `umd-layout-space-horizontal-small` (992px), centred — the same lock a card list uses.

Wider locks let the tab row sprawl: the buttons space out across 1280px or 1600px while the panel content beneath them is short link lists or a paragraph, so the row stops reading as a control for the content under it, and it no longer lines up with the centred `umd-element-section-intro` above it.

```html
<!-- ✓ Landing page: intro and tabs share one section and one narrow lock -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-small">
    <umd-element-section-intro class="umd-layout-vertical-landing-child">
      <h2 slot="headline">Information for...</h2>
    </umd-element-section-intro>
    <umd-element-tabs>
      <div slot="tabs">
        <div data-title="Students">…</div>
        <div data-title="Alumni">…</div>
      </div>
    </umd-element-tabs>
  </div>
</section>
```

Interior pages are governed by their own column widths (`umd-layout-space-columns-left`) and are not covered by this rule.

### Video embeds on a landing page: `umd-layout-space-horizontal-small` or full bleed

A third-party video embed (`<iframe>`) has no design-system component and no
opinions of its own, so the page has to lock it. On a landing page use either:

- **`umd-layout-space-horizontal-small`** (992px) — the default. Keeps the video
  at reading width alongside the text it belongs to.
- **Full bleed** — no horizontal wrapper, when the video is the section.

Do not use the intermediate locks: at `-normal` or `-larger` a 16:9 embed grows
tall enough to push everything else off screen without reading as a
deliberate full-bleed moment.

Always give the iframe `width:100%; aspect-ratio:16/9; height:auto` rather than
the provider's fixed `width`/`height` attributes, or it will not scale.

Strip provider tracking parameters from the embed URL — YouTube's `?si=` is a
per-share token, not part of the embed.

### Quote uses `umd-layout-space-horizontal-normal`

`umd-element-quote` is not full-bleed. Wrap it in `.umd-layout-space-horizontal-normal` (1280px) to constrain its width and maintain consistent page gutters:

```html
<div class="umd-layout-space-horizontal-normal">
  <umd-element-quote>
    <p slot="quote">Quote text here.</p>
    <p slot="attribution">Person Name, Title</p>
  </umd-element-quote>
</div>
```

### Short quotes use `data-visual-size="large"` (150 characters or fewer)

When the quote text is **150 characters or fewer (including spaces)**, add `data-visual-size="large"` to scale the text up — a short quote reads as undersized at the default scale. Above 150 characters, omit it (the default scale keeps a long quote from overflowing its column). This applies to **both** the standalone `umd-element-quote` and a `umd-element-quote` placed in the `content` slot of `umd-layout-image-expand`.

```html
<!-- ✓ Short quote (≤150 chars) → large -->
<umd-element-quote data-visual-size="large">
  <p slot="quote">This is our time to reinvent our University.</p>
  <p slot="attribution">President Darryl J. Pines</p>
</umd-element-quote>

<!-- ✓ Long quote (>150 chars) → default size, no attribute -->
<umd-element-quote>
  <p slot="quote">We must be united in our noble and fearless purpose, because celebrating differences and leveling societal inequities must be among our greatest strengths and our progress.</p>
  <p slot="attribution">Person Name</p>
</umd-element-quote>
```

`data-visual-size="large"` **renders natively as of 1.19.5** and needs no polyfill. Verified two ways with no injection present: locally (32px large vs 22px default at desktop, 22px vs 18px at mobile) and against the design system's own QA page at `qa-designteam.umd-servd.com/components/text-quotes`, where `large` renders 32px and both `data-visual-size="false"` and the attribute's absence render 22px — including on a quote inside `umd-layout-image-expand` with `data-visual-transparent="true"`, which is the configuration this rule is usually reached for.

It genuinely did not render at **1.18.12**, and the quote-size shadow injection in `OVERRIDES.md` exists for pages still pinned there. On 1.19.5 that injection is a no-op producing the identical 32px — do not add it to new pages, and drop it from a page when its cdn.js pin moves to 1.19.5.

### Quote attribution slots must use `<p>` — not `<cite>` or `<span>`

Both `slot="attribution"` and `slot="attribution-sub-text"` must use `<p>` tags. Using `<cite>` italicises the text and renders inline (no line break). Using `<span>` renders inline and runs attribution and sub-text together on one line.

```html
<!-- ✓ Correct — block elements, no italics, line break between -->
<umd-element-quote>
  <p slot="quote">Quote text here.</p>
  <p slot="attribution">Person Name</p>
  <p slot="attribution-sub-text">Title, Department</p>
</umd-element-quote>

<!-- ✗ Wrong — cite italicises and renders inline -->
<umd-element-quote>
  <cite slot="attribution">Person Name</cite>
  <span slot="attribution-sub-text">Title, Department</span>
</umd-element-quote>
```

### Extra properties required when wrapping `umd-element-section-intro-wide`

When `.umd-layout-space-horizontal-larger` wraps `umd-element-section-intro-wide`, three additional properties are required: `position: relative` (watermark span is `position:absolute`), `container-type: inline-size` (fires the component's internal `@container` query), and `isolation: isolate` (creates a local stacking context for watermark `z-index`). These are already defined in `styles/critical.css` — section 6.

**Only the `-larger` lock has these properties.** `critical.css` sets them on `.umd-layout-space-horizontal-larger` alone, so a watermark or `@container`-driven component inside a `-normal` or `-small` lock has no containing block or query container. Add them to that lock on the page if you need either.

`section-intro` (centered variant, `umd-element-section-intro`) constrains its own width internally and does not need a horizontal spacing wrapper.

---

## 13. Don't invent eyebrows — and keep them short

The `eyebrow` slot is optional on pathways, heroes, cards, and section intros. Only populate it when the source content explicitly includes a label or category above the headline. Do not invent one to fill the space or add context — an empty eyebrow slot is correct and intentional.

**Character limit: 16 characters maximum.** Eyebrows are visual labels — short category tags, not sentences. If the natural label exceeds 16 characters, either abbreviate it or omit the eyebrow entirely.

```html
<!-- ✓ Correct — no eyebrow in source, don't add one -->
<umd-element-pathway data-theme="dark">
  <h2 slot="headline">Choose Maryland</h2>
  ...
</umd-element-pathway>

<!-- ✓ Correct — short label from source content -->
<umd-element-hero>
  <p slot="eyebrow">Graduate School</p>  <!-- 14 chars ✓ -->
  <h1 slot="headline">Apply Today</h1>
</umd-element-hero>

<!-- ✗ Wrong — eyebrow fabricated to add context -->
<umd-element-pathway data-theme="dark">
  <p slot="eyebrow">Graduate Studies at Maryland</p>
  <h2 slot="headline">Choose Maryland</h2>
  ...
</umd-element-pathway>

<!-- ✗ Wrong — eyebrow too long (>16 chars) -->
<umd-element-hero>
  <p slot="eyebrow">Clark School of Engineering</p>  <!-- 26 chars ✗ -->
  <h1 slot="headline">Advancing the Future</h1>
</umd-element-hero>
```

### Home pages: the parent unit's name goes under the headline

On a site's home page, an eyebrow that names the unit the site belongs to ("A.
James Clark School of Engineering", "Department of Mechanical Engineering")
repeats what the header already says, and the hero renders it as a gold ribbon,
so the repeat becomes the loudest thing in the hero. *House practice.*

When the name has to stay, move it under the headline as the first line of the
hero's `text` slot, in bold capitals (as strategicplan.umd.edu does):

```html
<umd-element-hero data-theme="dark">
  <h1 slot="headline">Everything Clark School faculty and staff need, in one place</h1>
  <div slot="text">
    <p><strong style="text-transform: uppercase;">A. James Clark School of Engineering</strong></p>
    <p>Forms, policies, systems, rooms …</p>
  </div>
</umd-element-hero>
```

This is for home pages only. On a section page, an eyebrow that names the
section ("People &amp; HR") stays an eyebrow.

Write the name in normal case and capitalise it with CSS, so screen readers read
the words instead of spelling out letters. The style is inline because the hero
copies its `text` slot into its shadow root: the light-DOM `<strong>` is not
what renders, so a page class never reaches it.

---

## 14. `data-theme` does not cascade

Each component that needs dark (or any) theme styling must have `data-theme` set on it **individually**. A parent component's theme does not cascade into child components — even when a child is slotted inside a parent that has `data-theme="dark"`.

```html
<!-- ✓ Correct — each component gets its own data-theme -->
<umd-element-section-intro-wide data-theme="dark">
  <h2 slot="headline">Our Research</h2>
  <umd-element-call-to-action data-display="secondary" data-theme="dark" slot="actions">
    <a href="/research">Explore All</a>
  </umd-element-call-to-action>
</umd-element-section-intro-wide>

<!-- ✗ Wrong — CTA still renders with light styles -->
<umd-element-section-intro-wide data-theme="dark">
  <h2 slot="headline">Our Research</h2>
  <umd-element-call-to-action data-display="secondary" slot="actions">
    <a href="/research">Explore All</a>
  </umd-element-call-to-action>
</umd-element-section-intro-wide>
```

This applies to all nested component combinations: pathway + CTA, section-intro + CTA, card + CTA, etc. Always audit every child component when applying a dark theme.

---

## 15. Watermark pattern (`umd-text-decoration-watermark`)

The watermark is **not a component attribute** — it is a CSS utility class applied to a sibling `div` placed immediately before `umd-element-section-intro-wide`, inside the `.umd-layout-space-horizontal-larger` wrapper.

The span text should echo the headline. It is `aria-hidden="true"` and `role="presentation"` — purely decorative. The scroll-driven entrance animation fires automatically from the class.

### Light variant — `.umd-text-decoration-watermark`

```html
<div class="umd-layout-space-horizontal-larger">
  <div class="umd-text-decoration-watermark">
    <span aria-hidden="true" role="presentation">Featured Stories</span>
  </div>
  <umd-element-section-intro-wide>
    <h2 slot="headline">Featured Stories</h2>
    <umd-element-call-to-action data-display="secondary" slot="actions">
      <a href="/news">View All News</a>
    </umd-element-call-to-action>
  </umd-element-section-intro-wide>
</div>
```

### Dark variant — `.umd-watermark-dark`

```html
<div class="umd-layout-space-horizontal-larger">
  <div class="umd-watermark-dark">
    <span aria-hidden="true" role="presentation">Our Research</span>
  </div>
  <umd-element-section-intro-wide data-theme="dark">
    <h2 slot="headline">Our Research</h2>
    <umd-element-call-to-action data-display="secondary" data-theme="dark" slot="actions">
      <a href="/research">Explore All</a>
    </umd-element-call-to-action>
  </umd-element-section-intro-wide>
</div>
```

Note: `umd-element-call-to-action` requires its own `data-theme="dark"` — see rule 14.

### CSS

All watermark rules are defined in `styles/critical.css` — section 5. They are already included in the TEMPLATE.html `<style>` block.

**Critical:** All three watermark classes (`.umd-text-decoration-watermark`, `.umd-watermark`, `.umd-watermark-dark`) must be included in the base `:is()` selector. Omitting `.umd-watermark-dark` from the base selector means the dark variant span gets none of the positioning or font styles.

---

## 15b. `data-visual-*` boolean attributes need the literal `="true"`

The design system's boolean-ish attributes are checked with `isAttributeTrue`
against the **string `"true"`** — not by attribute presence. A bare attribute is
inert, and nothing warns:

```html
<!-- ✗ Inert — renders exactly like a card with no attribute at all -->
<umd-element-card data-visual-bordered>
<umd-element-card data-visual-image-aligned>

<!-- ✓ Applied -->
<umd-element-card data-visual-bordered="true">
<umd-element-card data-visual-image-aligned="true">
```

**There is no `data-aligned` attribute.** It appears nowhere in the design
system and matches nothing — the current name is `data-visual-image-aligned`,
with `aligned="true"` as the deprecated predecessor. A card written with
`data-aligned` simply does not align, silently.

The same pattern governs `data-visual-transparent="true"`,
`data-visual-size="large"`, and the rest of the `data-visual-*` family: check
`packages/model/source/attributes/checks.ts` when a visual attribute appears to
do nothing. Verified against 1.19.5.

---

## 16. Card overlay — `type="image"` is required for image backgrounds

`umd-element-card-overlay` has two visual modes: solid-color background (default) and image background. The image background variant requires the deprecated `type="image"` attribute — without it, `slot="image"` is silently ignored and the component renders as a solid-color card.

```html
<!-- ✓ Correct — image variant with type="image" -->
<umd-element-card-overlay type="image">
  <img slot="image" src="/news.jpg" alt="" />
  <h3 slot="headline"><a href="/news/story">Headline</a></h3>
  <p slot="eyebrow">Category</p>
</umd-element-card-overlay>

<!-- ✗ Wrong — image silently ignored, renders as solid-color card -->
<umd-element-card-overlay>
  <img slot="image" src="/news.jpg" alt="" />
  <h3 slot="headline"><a href="/news/story">Headline</a></h3>
</umd-element-card-overlay>
```

Note: This uses the deprecated `type` attribute, not `data-type`. The attribute name is confirmed from cdn.js source.

### A feature overlay card always gets `.size-large`

Whenever `umd-element-card-overlay` is used as a **feature**, add
`class="size-large"`. This is required, not a judgment call. A feature is any
overlay card that a section promotes above the items around it:

- the span-2 card in a feature grid (`umd-layout-grid-child-size-double`)
- the card in a sticky column (`slot="sticky-column"`) paired with a list
- a lone overlay card that leads its section

Without it the card uses the internal default height (360px → 424px), which
crops the image too tightly and gives the feature no more height than the cards
beside it. This holds for the text-only variant (no `type="image"`) too. It also
needs a grid parent to fill its height, as the next section explains.

```html
<!-- ✓ Feature in a 2+1+1 grid -->
<umd-element-card-overlay type="image" class="umd-layout-grid-child-size-double size-large">…</umd-element-card-overlay>

<!-- ✓ Feature in a sticky column -->
<div slot="sticky-column" class="umd-layout-grid-gap-stacked">
  <umd-element-card-overlay type="image" class="size-large">…</umd-element-card-overlay>
</div>
```

### `.size-large` needs a grid parent — in a block container the card renders 424px

`.size-large` sets `min-height: 560px` on the **host** (768px+), and the card's
shadow fills that box with `height: 100%` on `.card-overlay-image` and
`.card-overlay-image-container`.

A percentage height only resolves against a parent with a **definite** height.
As a plain block child the host is `height: auto` with a 560px floor — not
definite — so `height: 100%` does not resolve, the shadow falls back to its own
`min-height: 424px`, and the card renders **424px inside a 560px box**, leaving
136px of dead space beneath it.

Make the container a **grid** and the item is stretched to a definite height, so
the card fills. `umd-layout-grid-gap-stacked` does this for a single-item column
without an inline style:

```html
<!-- ✗ Wrong — plain block slot, card renders 424px in a 560px box -->
<div slot="sticky-column">
  <umd-element-card-overlay type="image" class="size-large">…</umd-element-card-overlay>
</div>

<!-- ✓ Right — grid parent stretches the host, card fills to 560px -->
<div slot="sticky-column" class="umd-layout-grid-gap-stacked">
  <umd-element-card-overlay type="image" class="size-large">…</umd-element-card-overlay>
</div>
```

This is why `.size-large` looks correct in the design system's own feature grids
(`umd-layout-grid-columns-*`, `umd-layout-grid-child-size-double`) and looks
broken the first time it is used outside one — a sticky column, a bare `<div>`,
a flex **column** (whose stretch is horizontal, so it does not help either).

**Do not "fix" this with a shadow injection.** It is not a component bug; it is a
CSS percentage-height resolution rule, and the component behaves correctly in
the layout it is designed for. Verified against 1.19.5: block parent 424px,
grid parent 560px, flex-column 424px.

### The image variant cuts `slot="text"` at 280 characters

With an image, `umd-element-card-overlay` keeps the first 280 characters of `slot="text"` and appends ` ...`, even mid-word. The copy is removed from the shadow DOM, so CSS cannot bring it back, and no attribute or variable changes the limit. Without an image, the color variant renders the full text. Measured at components 2.0.0 and 2.1.0, with and without `slot="actions"`.

Check the length of source copy before choosing the image variant. Copy over the limit needs a decision about the card, not a workaround.

### When the source has any image, use the image variant

When recreating an existing page, if a destination/link card on the source has any accompanying icon, photo, or banner crop, use `umd-element-card-overlay type="image"` and put the source image in `slot="image"` — even when the card has no body copy. The image is part of the navigational affordance and a text-only card loses that signal. Only fall back to text-only link cards (the no-image overlay card pattern in `LAYOUT-PATTERNS.md` "Link Cards Grid") when no image is available.

### CTA pattern: pick one, apply uniformly across the row

Overlay cards in a grid must use **one** of the following CTA patterns, applied consistently to every card in the row. Do not mix patterns within a single grid.

| Pattern | When to use | Implementation |
|---|---|---|
| **Headline link only** | Editorial / news lists where the headline is the affordance | `<h3 slot="headline"><a href="…">Title</a></h3>` and **omit** `slot="actions"` and `slot="cta-icon"` |
| **Icon CTA** | Compact link rows (no body copy) | `<a slot="cta-icon" href="…">Read more</a>` on every card |
| **Secondary CTA** | Featured cards with body copy that need an explicit button | `<umd-element-call-to-action data-display="secondary">` on every card |

Do **not** use `data-display="primary"` or `data-display="outline"` inside `umd-element-card-overlay`. Primary buttons fight the image for attention; outline (white-fill) reads as a different component class than its neighbors and breaks row rhythm. Secondary is the only button display sanctioned for overlay cards.

### `data-theme="dark"` must be set on both the card AND the CTA

Image-overlay cards render a dark scrim over the image, so text/icons must be white. `data-theme="dark"` does **not** propagate from the host card through to slotted children — each `umd-element-call-to-action` inside `slot="actions"` needs its own `data-theme="dark"`, otherwise the CTA label/icon render in their default light-theme black and become illegible against the scrim.

```html
<!-- ✓ Correct — theme set on both card and CTA -->
<umd-element-card-overlay type="image" data-theme="dark">
  <img slot="image" src="/img.jpg" alt="" />
  <h3 slot="headline"><a href="/">Title</a></h3>
  <div slot="actions">
    <umd-element-call-to-action data-display="secondary" data-theme="dark">
      <a href="/">Learn more</a>
    </umd-element-call-to-action>
  </div>
</umd-element-card-overlay>

<!-- ✗ Wrong — CTA missing data-theme="dark" → black text on dark scrim -->
<umd-element-card-overlay type="image" data-theme="dark">
  …
  <umd-element-call-to-action data-display="secondary">
    <a href="/">Learn more</a>
  </umd-element-call-to-action>
</umd-element-card-overlay>
```

---

## 17. Image expand (`umd-layout-image-expand`)

### Text must be explicitly white (raw HTML content)

The image-expand component does **not** support `data-theme`. It has no internal text color styling — the shadow DOM text-lock container defaults to `color: rgb(0, 0, 0)` (black). Since content overlays the image with a dark semi-transparent overlay (`rgba(0,0,0,0.65)`), black text is invisible.

**When placing raw HTML in the `content` slot, use UMD typography classes for headings and the dark rich-text class for body copy.** Do NOT use inline `font-family`, `font-size`, `font-weight`, `line-height`, or `margin` — those duplicate the design system and are the primary source of styling regressions in this component.

**The content slot has one canonical shape — copy it, don't compose it.** Three things in it are not optional, and pages that improvised them have shipped wrong:

| Piece | Why |
|---|---|
| `class="block max-w-[480px] w-full mr-auto"` on `div[slot="content"]` (or `ml-auto` to sit right) | The shadow text-lock is full-width. Without a cap the heading runs across the whole image; `max-w-[800px]` is the *interior content column* width and is wrong here — it was used once and read as "too wide". |
| `umd-text-line-adjustent` on the `h2` | Draws the 2px red bar 24px left of the heading. It is the design's signature for this component; leaving it off is the other half of "looks off". `umd-adjacent-line-text` is the deprecated alias of the same rule — don't use it in new pages. |
| An inner `<div>` wrapping the heading, copy and actions | Keeps the stack one flex item inside the text-lock. |

The red bar ships upstream in `element.min.css` (`element.text.line.adjustent`) and is also mirrored in `styles/critical.css` §9, so no page CSS is needed — only the class.

A heading on its own is fine — drop the rich text and actions, keep the width, wrapper and line.

```html
<!-- ✓ Correct — capped width, red line, UMD typography, dark rich text -->
<umd-layout-image-expand>
  <div slot="content" class="block max-w-[480px] w-full mr-auto">
    <div>
      <h2 class="umd-sans-largest-uppercase text-white mb-md umd-text-line-adjustent">Section Heading</h2>
      <div class="umd-text-rich-advanced-dark mb-sm">
        <p>Supporting text for this section.</p>
      </div>
      <div class="umd-layout-grid-inline-tablet-rows">
        <umd-element-call-to-action data-display="primary" data-theme="dark">
          <a href="/learn-more">Learn More</a>
        </umd-element-call-to-action>
      </div>
    </div>
  </div>
  <img slot="image" src="/feature.jpg" alt="" />
</umd-layout-image-expand>

<!-- ✗ Wrong — interior-column width and no red line (renders too wide, unadorned) -->
<umd-layout-image-expand>
  <div slot="content" class="block max-w-[800px] w-full mr-auto">
    <h2 class="umd-sans-largest-uppercase text-white">Section Heading</h2>
  </div>
  <img slot="image" src="/feature.jpg" alt="" />
</umd-layout-image-expand>

<!-- ✗ Wrong — inline font declarations duplicate the DS and create regressions -->
<umd-layout-image-expand>
  <div slot="content">
    <div>
      <h2 style="color:white; font-family:'Interstate',Helvetica,Arial,Verdana,sans-serif; font-weight:700; font-size:clamp(22px,2.5vw,38px); line-height:1.2em; margin:0 0 24px;">Section Heading</h2>
      <p style="color:white; font-size:18px; line-height:1.5em; margin:0 0 32px;">Supporting text.</p>
    </div>
  </div>
  <img slot="image" src="/feature.jpg" alt="" />
</umd-layout-image-expand>

<!-- ✗ Wrong — text renders black, invisible on dark overlay -->
<umd-layout-image-expand>
  <div slot="content">
    <div>
      <h2>Section Heading</h2>
      <p>Supporting text.</p>
    </div>
  </div>
  <img slot="image" src="/feature.jpg" alt="" />
</umd-layout-image-expand>
```

Available heading scale classes (from `typography.min.css`): `umd-sans-smaller`, `umd-sans-small`, `umd-sans-medium`, `umd-sans-large`, `umd-sans-larger`, `umd-sans-largest`, `umd-sans-largest-uppercase`. Pair with `text-white` and spacing utilities (`mb-md` = 24px, `mb-sm` = 16px) — these are defined in `styles/critical.css`. Body copy takes `umd-text-rich-advanced-dark` (or `umd-text-rich-simple-large-dark` for a single large paragraph).

### Placing a quote inside image-expand — use `data-visual-transparent="true"`

When `umd-element-quote` is placed in the `content` slot, add `data-visual-transparent="true"` to the quote component. This removes the quote's opaque background card so the image shows through. The quote's `data-theme="dark"` then handles all text color internally — no `color: white` inline styles needed on the slot content.

Also constrain the quote panel width and align it using utility classes directly on `div[slot="content"]` — the shadow DOM's text-lock is full-width by default. Use these classes on the slot element itself (not a child wrapper). The utility classes (`.max-w-[480px]`, `.w-full`, `.block`, `.mr-auto`) are defined in `styles/critical.css` — section 9 and already included in the TEMPLATE.html `<style>` block.

```html
<!-- ✓ Correct — transparent quote, constrained and left-aligned -->
<umd-layout-image-expand>
  <div slot="content" class="block max-w-[480px] w-full mr-auto">
    <umd-element-quote data-display="featured" data-theme="dark" data-visual-transparent="true">
      <p slot="quote">Quote text here.</p>
      <p slot="attribution">Person Name</p>
      <p slot="attribution-sub-text">Title, Department</p>
    </umd-element-quote>
  </div>
  <img slot="image" src="/feature.jpg" alt="" />
</umd-layout-image-expand>

<!-- ✗ Wrong — inline styles on a child wrapper div instead of the slot element -->
<div slot="content">
  <div style="display: block; width: 100%; max-width: 480px; margin-right: auto;">
    ...
  </div>
</div>

<!-- ✗ Wrong — opaque card blocks the image -->
<umd-element-quote data-display="featured" data-theme="dark">...</umd-element-quote>
```

### CORRECTED — a dark section wrapper is NOT required

This section previously read "Always wrap `umd-layout-image-expand` in a section
with `background: #000`." That rule was wrong, and following it hid the real
problem rather than fixing it.

**What the rule was really chasing:** black text appearing on top of the
component. That is a genuine and serious failure — the content sits on a dark
overlay, so black text is invisible — but a dark *page* background does nothing
to prevent it. `color` does not inherit from an ancestor's `background-color`.

Measured against the current pin, same markup, only the wrapper differing:

| Slot content | Wrapper | Heading | Body |
|---|---|---|---|
| No color classes | none | `rgb(0,0,0)` | `rgb(69,69,69)` |
| No color classes | `background: #000` | `rgb(0,0,0)` | `rgb(69,69,69)` |
| Dark classes (below) | none | `rgb(255,255,255)` | `rgb(255,255,255)` |

The wrapper changes nothing. The colour classes are the whole fix.

**The actual invariant: content in this component must always be white/light.**
The component has no `data-theme` and no internal text colour, so every text
node in `slot="content"` must carry its colour explicitly — `text-white` on
headings, `umd-text-rich-advanced-dark` (or `umd-text-rich-simple-large-dark`)
on body copy, `data-theme="dark"` on nested components. See "Text must be
explicitly white" at the top of this section for the full markup.

**What production does:** the `umd.edu` Academics panel uses
`<section class="umd-layout-space-vertical-landing">` with no background at all
— every ancestor up to `<html>` computes `rgba(0,0,0,0)`. A dark wrapper is
allowed where a design calls for it, but it is not required and must never be
relied on for legibility.

### Full-bleed — no horizontal spacing, no max-width on host

The component is full-bleed (same rule as pathway and hero — see §12). Do **not** wrap in a horizontal spacing class. The shadow DOM applies its own internal `max-width: 1600px` on the text-lock container, with `margin: 0 auto` and responsive padding (`24px` → `48px` → `64px`). Setting `max-width` on the host will break the full-bleed image animation.

### Critical CSS for the host

The host element requires `width: 100%` in critical CSS. Without it, the host collapses to content width and the 100vw image animation breaks. This is already defined in `styles/critical.css` — section 1, GROUP 3.

### Summary of gotchas

| Issue | Symptom | Fix |
|---|---|---|
| No `color: white` on raw text | Text invisible (black on dark overlay) | Use `umd-sans-*` + `text-white` on headings; `umd-text-rich-simple-large-dark` on body copy — do NOT use inline font declarations |
| Inline `font-family`/`font-size`/`font-weight` on content | Styling regressions, design system drift | Delete inline styles; use UMD typography classes (see §17 examples) |
| Quote has opaque background | Background card blocks image | Add `data-visual-transparent="true"` to `umd-element-quote` |
| Quote fills full width | Quote panel too wide, poor composition | Add `max-width: 480px` + `margin-left/right: auto` on `div[slot="content"]` |
| No dark section wrapper | White gaps around image during scroll | Wrap in `<section style="background:#000;">` |
| Missing `width: 100%` | Component collapses to narrow strip | Add to critical CSS (see GROUP 3 in TEMPLATE.html) |
| `max-width` on host | Image animation clipped | Remove — shadow DOM handles text-lock max-width internally |
| No `data-theme` attribute | (N/A — attribute does not exist) | Use `data-visual-transparent="true"` + `data-theme="dark"` on quote instead |

---

## 18. Rich text advanced pattern (`umd-text-rich-advanced`)

`umd-text-rich-advanced` is a **CSS class** (not a component). It creates a styled content area for editorial copy: 18px body text (paragraph line height comes from the base `p` rule: 1.375 below 1024px, 1.55 from 1024px up), and animated red-underline link hover. The dark variant is `umd-text-rich-advanced-dark` — a separate class, not an attribute.

Full HTML examples, CSS definitions, and all supporting layout classes are in **LAYOUT-PATTERNS.md**.

### Key gotchas

**Dark backgrounds require the `-dark` class variant:**

```html
<!-- ✓ Correct on dark background -->
<div class="umd-text-rich-advanced-dark">...</div>

<!-- ✗ Wrong — links render black, invisible on dark -->
<div class="umd-text-rich-advanced">...</div>
```

**Inline headers/eyebrows need an explicit text color — they are NOT black by default:**

The typography classes (`umd-sans-large`, `umd-sans-larger-bold`, `umd-sans-extralarge-bold`) set font only — **no color**. Text color is inherited, and the design system's `base.min.css` defaults body/paragraph copy to the DS gray `#454545`. So a rich-text section eyebrow or header renders **dark gray, not black**, unless you say otherwise. This is a common regression: the eyebrow label above a rich-text block (e.g. "Study Here", "Make UMD Yours") looks muddy gray instead of a crisp black header.

- **Light background:** add `text-black` to the header/eyebrow `<p>`.
- **Dark background:** add `text-white` (also required so the header isn't near-invisible on the dark band).

Define `.text-black { color: #000; }` / `.text-white { color: #fff; }` in your `<style>` block (both ship in `critical.css`).

```html
<!-- ✓ Light background — crisp black eyebrow/header -->
<p class="text-black umd-sans-large">Study Here</p>

<!-- ✓ Dark background -->
<p class="text-white umd-sans-larger-bold">Inline headline</p>

<!-- ✗ Wrong — inherits DS #454545 gray (light) / invisible (dark) -->
<p class="umd-sans-large">Study Here</p>
```

**Inline typography uses `<p>` not heading tags:**

Inline headline elements inside `umd-text-rich-advanced` are styled `<p>` elements, not `<h2>` etc. Heading tags carry semantic weight and should only be used for the section headline above the grid.

**A true large headline must sit OUTSIDE the rich-text wrapper:**

`.umd-text-rich-advanced > *` sets `font-size: 18px` on every direct child, which flattens any `umd-sans-*` size applied to an element *inside* the block — the weight still applies, but a 32px `umd-sans-extralarge-bold` collapses to 18px. So a real section headline must be a **sibling above** the rich-text block, not a child of it, with `umd-layout-space-vertical-headline-large` for the gap to the body. This is the mechanical reason heading tags belong above the grid (see the previous gotcha), and it is what the two-column image + text (zig-zag) pattern in LAYOUT-PATTERNS.md relies on.

**The lock for these sections is `umd-layout-space-horizontal-small` (992px):**

These rich text sections use the 992px lock, not the 1280px normal lock. See §12 for the full CSS.

**CTAs inside rich text wrap in `umd-layout-grid-inline-tablet-rows`:**

Do not place `umd-element-call-to-action` directly in the rich text div without a wrapper. The `umd-layout-grid-inline-tablet-rows` wrapper handles stacking on mobile and inline flex at tablet+. Each CTA still needs its own `data-theme="dark"` on dark backgrounds (theme does not cascade — see §14).

**Accordion bodies are rich text.** The accordion leaves its `text` slot
unstyled on purpose. Put `umd-text-rich-advanced` on the slot element, or links
render browser-default blue and lists lose their spacing (*Defect*;
`check-markup.py` warns with `accordion-text-unstyled`):

```html
<umd-element-accordion-item>
  <p slot="headline">Graduate students</p>
  <div slot="text" class="umd-text-rich-advanced">
    <h3 class="umd-sans-large">Assistantship resources</h3>
    <ul><li><a href="…">Policies for graduate assistantships</a> (Graduate Catalog)</li></ul>
  </div>
</umd-element-accordion-item>
```

- **Sub-headings inside a body are `<h3 class="umd-sans-large">`**: 18px bold.
  A bare `<h3>` renders at body size and weight and disappears; a
  `umd-sans-extralarge` heading (32px) outshouts the accordion's own headline.
- **List items hold their content directly**, not in a `<div>`. The extra block
  box adds nothing and can wrap the text after a link onto its own line.

---

## 19. No vertical spacing between adjacent dark sections

`umd-layout-vertical-landing` adds `margin-bottom` to create a gap to the next section. When the page background is white, this gap shows as white space. When two consecutive sections are both dark (e.g. a dark hero followed by a `umd-layout-background-full-dark` section), that white margin punches a visible gap between them.

**Rule:** Remove `umd-layout-vertical-landing` from a section when the section immediately following it is dark.

```html
<!-- ✓ Correct — dark hero flows flush into dark rich text section -->
<section>
  <umd-element-hero data-display="overlay" data-theme="dark">...</umd-element-hero>
</section>

<section class="umd-layout-background-full-dark umd-layout-vertical-landing">
  ...
</section>

<!-- The dark section itself keeps umd-layout-vertical-landing for the gap
     after it, before the next (non-dark) section. -->

<!-- ✗ Wrong — margin-bottom on hero section creates white gap -->
<section class="umd-layout-vertical-landing">
  <umd-element-hero data-display="overlay" data-theme="dark">...</umd-element-hero>
</section>

<section class="umd-layout-background-full-dark umd-layout-vertical-landing">
  ...
</section>
```

This applies to any dark-to-dark transition: hero → dark section, dark section → dark section, dark pathway → dark section, etc. The section that provides spacing is always the one that comes **before** the next non-dark section — keep `umd-layout-vertical-landing` on that one.

---

## 20. Sticky columns — slot content patterns

`umd-element-sticky-columns` is a layout container. The component itself has no opinions about how slot content is styled — you are responsible for applying the correct UMD typography and layout classes inside each slot.

### When to use sticky-columns

Use `umd-element-sticky-columns` when any of the following conditions apply:

- **Meaningful intro text** — even a 2-sentence paragraph qualifies. The sticky column keeps the editorial context visible while the user scrolls the content column. A single short label or eyebrow alone is not enough.
- **Visual breathing room** — when a section would otherwise be a long run of stacked rows (many card rows, a long event list, a tall accordion), the sticky column breaks up the monotony and adds white space that improves readability.
- **Featured item + list** — when there is a featured event, article, special link, or imagery that you want to pair with a scrollable list. Use the overlay card or event feature in the sticky column; the list goes in the static column. This signals editorial hierarchy — one thing is promoted, the rest are browsable.

**On a landing page, an accordion stack with a heading and intro text is a sticky-columns case.** (Sticky columns are landing-only: on an interior page, put the heading and a sentence of rich text above the accordions, in the content column.) The heading and intro go in the sticky column; the accordions go in the static column as direct children, with no `umd-layout-grid-gap-stacked` wrapper, so they keep their own 8px gap (§32). Set `data-layout-position` to the sticky header's height.

**Do not use sticky-columns** when intro copy is absent or when the content column is short enough to read without scrolling — the layout loses its purpose if nothing actually sticks.

### Sticky column (left — sticks while user scrolls)

Use the following pattern, verified against umd.edu production markup:

```html
<div slot="sticky-column">
  <h2 class="umd-sans-largest-uppercase mb-md">Section Heading</h2>
  <div class="umd-text-rich-advanced mb-sm">
    <p>Supporting body copy at 18px.</p>
  </div>
  <div class="umd-layout-grid-inline-tablet-rows">
    <umd-element-call-to-action data-display="secondary">
      <a href="/page">Learn More</a>
    </umd-element-call-to-action>
  </div>
</div>
```

- `umd-text-decoration-eyebrow` — the eyebrow above the heading: 12px, 700, uppercase, 0.6px letter-spacing. **Use this, not `umd-sans-smaller`** — the small sans class is body-scale text and reads as a stray line rather than a label. It is the same treatment pathway eyebrows use, so feature lockups match across components. Ships in the CDN `element.min.css`, not `critical.css`. Pair with `mb-sm`.
- `umd-sans-largest-uppercase` — 800-weight uppercase heading, scales from 32px → 44px
- `mb-md` — 24px bottom margin between heading and body copy
- `umd-text-rich-advanced` — 18px body copy with animated red underline links
- `mb-sm` — 16px bottom margin between body copy and CTA
- `umd-layout-grid-inline-tablet-rows` — stacks CTA(s) on mobile, inline flex at 650px+

### Static column (right — scrolls normally)

Wrap content in `umd-layout-grid-gap-stacked` — a single-column grid with 24px gap. Do **not** use a custom CSS grid. For stats, use `data-animation="offset"` on each `umd-element-stat`:

```html
<div slot="static-column">
  <div class="umd-layout-grid-gap-stacked">
    <umd-element-stat data-visual-size="large" data-decoration-line data-animation="offset">
      <span slot="stat">44k</span>
      <div slot="text"><p>Combined graduates and undergraduates</p></div>
    </umd-element-stat>
    <umd-element-stat data-visual-size="large" data-decoration-line data-animation="offset">
      <span slot="stat">400k</span>
      <div slot="text"><p>Alumni around the world</p></div>
    </umd-element-stat>
  </div>
</div>
```

- `umd-layout-grid-gap-stacked` — `display: grid; grid-template-columns: 1fr; gap: 24px` — items stack vertically
- `data-animation="offset"` — scroll-triggered entrance animation on each stat

### CSS

All sticky columns utility classes (`.umd-layout-grid-gap-stacked`, `.umd-sans-largest-uppercase`, `.mb-md`, `.mb-sm`) are defined in `styles/critical.css` — sections 8, 9, and 13. They are already included in the TEMPLATE.html `<style>` block.

### Host attributes

Always apply the horizontal spacing class and sticky offset on the host element:

```html
<umd-element-sticky-columns
  class="umd-layout-space-horizontal-larger"
  data-layout-position="100px">
```

- `class="umd-layout-space-horizontal-larger"` — page gutters (1600px max-width)
- `data-layout-position="100px"` — sticky top offset; set to match your sticky nav height so the sticky column clears it when scrolling

### Landing-page only

`umd-element-sticky-columns` is **not allowed on interior pages**. Interior pages conform to their own layout widths and column structure. Only use sticky-columns on landing pages.

---

## 21. Interior page layout

Interior pages are distinct from landing pages in structure, available components, spacing classes, and critical CSS requirements. All rules in this section are verified from the production UMD.edu stylesheet and HTML.

**Commit to one layout.** Don't set an interior hero (`umd-element-hero-minimal`) over landing locks and landing components, or a landing hero over an interior column. *House practice.*

**Which pages are landing pages: the page a main-nav section link points to.** Those take the landing layout throughout: landing hero (§22), landing locks, landing spacing. Every page below them is an interior page, whatever its content, with the minimal hero and one interior column. Decide from the site's navigation, not from how much the page holds or how visual it is, so that every section of a site gets the same treatment. Exceptions are allowed where a page's role calls for it, and should be few and named: on ClarkNet, Getting Started is a landing page because it is the site's front door for new staff, though it sits under People & HR, and Staff & Hiring, which the People & HR link points to, is an interior page of policies and templates. *House practice.*

---

### Critical CSS — interior page additions

All interior page CSS is now included in `styles/critical.css` and the TEMPLATE.html `<style>` block. No additional CSS is needed for interior pages beyond what the template already provides. The relevant sections in `styles/critical.css` are:

- **Section 1** — Component registration: `umd-element-nav-slider`, `umd-element-media-inline`, and `umd-element-breadcrumb` are in GROUP 2
- **Section 3** — Vertical spacing: interior spacing aliases (`.umd-layout-space-vertical-interior*` and `.umd-layout-vertical-interior*`)
- **Section 9** — Typography: `.umd-sans-larger-bold`, `.text-black`
- **Section 10** — Rich text: `.umd-text-rich-advanced` (light and dark variants)
- **Section 11** — Interior layout: `.umd-layout-space-columns-left`, `.max-w-[800px]`

---

### Page HTML skeleton

The correct element order for an interior page. Note that the breadcrumb and the columns layout each have their **own** `umd-layout-space-horizontal-larger` wrapper — they are not nested inside a shared outer div.

```html
<!-- Full-width: always outside any wrapper -->
<umd-element-navigation-utility data-alert-off="true" ...></umd-element-navigation-utility>
<umd-element-navigation-header sticky class="umd-layout-space-horizontal-full">...</umd-element-navigation-header>

<!-- Hero: full-width, no spacing class on <section> -->
<section>
  <umd-element-hero data-layout-height="small">...</umd-element-hero>
</section>

<!-- Breadcrumb: own horizontal wrapper + vertical spacing -->
<div class="umd-layout-space-horizontal-larger umd-layout-space-vertical-interior">
  <umd-element-breadcrumb>
    <div slot="paths">
      <a href="/" aria-label="Return Home"><span aria-hidden="true">Home</span></a>
      <a href="/section"><span>Section Name</span></a>
      <p aria-label="Current Page"><span>Current Page Title</span></p>
    </div>
  </umd-element-breadcrumb>
</div>

<!-- Columns layout: own horizontal wrapper -->
<div class="umd-layout-space-horizontal-larger">
  <div class="umd-layout-space-columns-left">
    <div id="umd-shell-sidebar-container">
      <!-- umd-element-nav-slider (optional) -->
    </div>
    <div id="umd-shell-content" class="max-w-[800px]">
      <!-- content sections -->
    </div>
  </div>
</div>

<footer>
  <umd-element-footer>...</umd-element-footer>
</footer>
```

---

### Heroes available on interior pages

Two hero options are used on interior pages:

**1. Background hero — small (`umd-element-hero`)**

Standard background hero with `data-layout-height="small"`. Available in two text alignments (see §22 — standard/background is the default, not overlay):

| Variant | Attributes |
|---|---|
| Left text (default) | `data-layout-height="small"` |
| Centered text | `data-layout-height="small" data-layout-text="center"` |

The `data-display="overlay"` attribute is an **explicit design choice** for the overlay variant. Do not add it to interior page heroes unless specifically requested.

**2. Minimal hero (`umd-element-hero-minimal`)**

No background image required. Three theme states for interior use:

| Variant | Attribute |
|---|---|
| No background (default) | *(omit `data-theme`)* |
| Light background | `data-theme="light"` |
| Dark background | `data-theme="dark"` |

> `data-theme="maryland"` (red background) is available but **not typically used** on interior pages.

All full-height heroes (`hero-expand`, `hero-logo`, `hero-grid`, `hero-brand-video`) and non-small standard hero variants are **landing-page only** — do not use on interior pages.

---

### Breadcrumb

Always use `umd-element-breadcrumb` — never a hand-coded `<nav>` or `<ol>`. Place it after the hero, before the columns layout, in its own wrapper div carrying both the horizontal lock and the vertical spacing class. The component handles all separator, link, and current-page styling internally.

```html
<div class="umd-layout-space-horizontal-larger umd-layout-space-vertical-interior">
  <umd-element-breadcrumb>
    <div slot="paths">
      <a href="/" aria-label="Return Home"><span aria-hidden="true">Home</span></a>
      <a href="/about"><span>About</span></a>
      <p aria-label="Current Page"><span>Traditions of the Past</span></p>
    </div>
  </umd-element-breadcrumb>
</div>
```

Rules for `slot="paths"` content:
- First link: `<a href="/" aria-label="Return Home"><span aria-hidden="true">Home</span></a>`
- Intermediate links: `<a href="..."><span>Label</span></a>`
- Current page: `<p aria-label="Current Page"><span>Label</span></p>` (not a link)
- **Every crumb before the current page is a link.** The component draws a separator only after a link (`.breadcrumb-path + *::before`), so an unlinked crumb in the middle runs straight into the next one ("People &amp; HRStaff &amp; Hiring"). If a level has no page of its own, leave it out of the trail. *Defect.*
- On a landing-layout page the breadcrumb sits in the same place: after the hero, in its own wrapper with the page's width lock.

---

### Sidebar + content column layout

Interior pages that include a left nav use **`umd-layout-space-columns-left`** — a production UMD layout class. Do **not** write a custom CSS grid. The base flex and column-width rules come from `layout.min.css` via CDN; critical CSS adds `align-items: flex-start` and `flex-shrink: 0` as supplements that upstream omits.

| Breakpoint | Behaviour |
|---|---|
| <768px | Single column, sidebar hidden |
| 768px–1023px | Flex row, sidebar hidden (`display: none`) |
| ≥1024px | Sidebar visible: 242px wide, 120px gap, content fills remainder |

The content column carries `max-w-[800px]` to cap editorial text at 800px. This is a Tailwind utility and must also be defined in critical CSS.

---

### Left navigation (sidebar)

`umd-element-nav-slider` is interior-only. It uses a two-level slot structure (verified from production UMD.edu HTML):

```html
<umd-element-nav-slider>
  <!-- LEVEL 1: parent section — renders BOLD as a section label -->
  <div slot="primary-slide-links">
    <a href="/about" data-child-ref="about-section"><span>About UMD</span></a>
  </div>
  <!-- LEVEL 2: child pages — renders at normal weight -->
  <!-- data-active = open on page load; also triggers the "back" indicator -->
  <!-- data-selected = current page link -->
  <div slot="children-slides">
    <div data-active data-parent-ref="about-section">
      <a href="/about/history"><span>History &amp; Traditions</span></a>
      <a href="/about/traditions-of-the-past" data-selected><span>Traditions of the Past</span></a>
      <a href="/about/symbols"><span>University Symbols</span></a>
    </div>
  </div>
</umd-element-nav-slider>
```

Slot rules:
- `slot="primary-slide-links"`: Use `<div>` (not `<nav>`). Links here render **bold** — section headers only, not individual page links.
- `slot="children-slides"`: `<div data-parent-ref="{id}">` groups. `data-active` opens the panel on load and triggers the "back" indicator. `data-selected` marks the current page.
- `data-child-ref` on the parent link must exactly match `data-parent-ref` on the children group.
- Wrap all link text in `<span>`.

---

### Spacing rules — interior pages

Interior pages use the `umd-layout-space-vertical-interior` and `umd-layout-space-vertical-interior-child` classes. The `umd-layout-vertical-interior*` aliases are combined in the same CSS rule and both work — prefer the `umd-layout-space-*` form (matches production).

**`umd-layout-space-vertical-interior`** — on each top-level `<section>` within the content column. Controls space between major content blocks:

| Breakpoint | `margin-bottom` |
|---|---|
| Default (mobile/tablet) | 56px |
| ≥1024px | 80px |

**`umd-layout-space-vertical-interior-child`** — on the heading or element directly above grouped content within a section. Controls space between a section heading and what follows it:

| All breakpoints | 32px `margin-bottom` |
|---|---|

Never use `umd-layout-vertical-landing` or `umd-layout-vertical-landing-child` on interior pages.

---

### Typography — interior content column

All headings and body copy inside the `max-w-[800px]` content column require explicit CSS classes. These classes are **not** part of `cdn.js` — they must be declared in critical CSS.

**Headings (H2, H3):**
```html
<h2 class="umd-layout-space-vertical-interior-child text-black umd-sans-larger-bold">Section Title</h2>
```
- `umd-sans-larger-bold` — 22px / 700 weight / 1.25em line-height at desktop
- `text-black` — `color: #000`

**Body copy:**
```html
<div class="umd-text-rich-advanced">
  <p>Body copy. 18px / color #454545. Line height is 1.375 below 1024px and 1.55 from 1024px up.</p>
  <p>Second paragraph — 24px top margin from first-child exception.</p>
</div>
```
- `umd-text-rich-advanced` sets size, color, paragraph spacing, and link styles
- Always wrap `slot="text"` content in `umd-text-rich-advanced` inside `umd-element-media-inline`

---

**The `umd-sans-*` sizes can scale with the viewport.** Stylesheet 2.1.0:

| Class | Below 650px | 650–1023px | 1024px and up |
|---|---|---|---|
| `umd-sans-large` | 18px | 18px | 18px |
| `umd-sans-larger-bold` | 18px | `calc(18px + 0.3vw)` | 22px |
| `umd-sans-extralarge-bold` | 22px | `calc(18px + 1.16vw)` | 32px |

`umd-sans-larger-bold` reaches about 21px at 1023px, then steps up to 22px. Give the viewport when quoting a measurement, and never restate these classes with a fixed `font-size`.

**Classes and utilities that look real but do nothing:**
- `umd-sans-large-bold` does not exist and computes 16px / 400. `umd-sans-large` is already bold.
- `mt-md`, `mt-lg` and `mt-xl` compute to a 0 margin. `umd-layout-space-vertical-interior-child` sets `margin-bottom` only, so an element following a block of copy needs a page-level rule for its gap.

### Component subset — interior pages

Only the following components are used on interior page layouts. Do not place landing-page-only components on interior pages.

**Always on every page**
- Global university header (`umd-element-navigation-utility`)
- Site header with navigation (`umd-element-navigation-header` + `umd-element-nav-item`)
- Footer (`umd-element-footer`)

**Heroes — interior options only**
- Background hero small — `umd-element-hero` with `data-layout-height="small"`
- Minimal hero — `umd-element-hero-minimal`

**Content — available on interior pages**
- Inline media (`umd-element-media-inline`) — primary editorial content component
- Headlines and rich text (`umd-text-rich-advanced` CSS class)
- Standard cards (`umd-element-card`) — block and list variants
- Overlay cards (`umd-element-card-overlay`)
- Event cards and event lists (`umd-element-event`)
- Events list feed (`umd-feed-events-list`)
- Standard carousel *(not yet in registry)*
- Banner promo *(not yet in registry)*
- Accordion *(not yet in registry)*
- Quote (`umd-element-quote`)
- Logo grid *(not yet in registry)*
- Stat layouts (`umd-element-stat`)
- People cards — list and block *(not yet in registry)*
- Bio card *(not yet in registry)*
- Tabs *(not yet in registry)*

**Landing-page only — do not use on interior pages**

`pathway`, `pathway-highlight`, `section-intro`, `section-intro-wide`, `image-expand`, `sticky-columns`, `card-icon`, `card-video`, `hero-expand`, `hero-logo`, `hero-grid`, `hero-brand-video`.

---

## 22. Default hero — standard, small on non-home landings, centered text

The default hero for landing pages is `umd-element-hero` with `data-display="standard"`. `standard` is not a value the hero reads: the standard layout is what it renders when `data-display` is absent or unrecognised (`components/source/web-components/hero/base.ts`, the final fall-through). So `data-display="standard"` works, and omitting `data-display` is the same thing; `check-markup.py` warns on the former. In this mode the image renders as a full background behind the text. **Do not default to `data-display="overlay"`** — the overlay variant is a specific design choice with different visual behavior (composited color overlay panel) and is reserved for when that effect is explicitly desired.

### Home vs. non-home landing

| Page type | Hero |
|---|---|
| **Site home page** | Full-height standard hero (omit `data-layout-height`). The home page can carry homepage-scale visual weight. |
| **Any other landing** (department, program, sub-section) | `data-display="standard" data-layout-height="small"`. A full-height hero on a non-home landing reads as a homepage and over-emphasizes the section. |
| **Interior page** | `data-display="standard" data-layout-height="small"` (same as non-home landing). See §21. |
| **Section landing page with no photography** | `data-display="stacked" data-theme="dark"` with no `image` slot. Only for pages that are landing pages; a reference page keeps `umd-element-hero-minimal` (§21). |
| **Text-over-image with overlay panel** | `data-display="overlay"` (any page type) — explicit design choice only. Since components 1.19.0 its text sits 30px left of the page's other sections above about 1660px (`ds-known-issues.json`: `hero-overlay-text-offset`); prefer the standard hero until that ships fixed. |

### Text alignment

`data-layout-text="center"` is the default in most cases. Use centered text when:

- The element directly below the hero is centered (e.g. a `umd-element-section-intro`, which is always centered). Vertical alignment continuity reads cleaner.
- The site has chosen centered as its default treatment.

Use left-aligned (omit `data-layout-text`) only when the hero contains its own subhead/CTAs that read better flush-left, or when an asymmetric composition is the intent.

```html
<!-- ✓ Non-home landing default -->
<section class="umd-layout-vertical-landing">
  <umd-element-hero data-display="standard" data-layout-height="small" data-layout-text="center">
    <h1 slot="headline">Page Title</h1>
    <img slot="image" src="/hero.jpg" alt="…" />
  </umd-element-hero>
</section>
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-larger">
    <umd-element-section-intro>
      <div slot="text"><p>Body sentence the page leads with.</p></div>
    </umd-element-section-intro>
  </div>
</section>

<!-- ✓ Home page — full-height -->
<umd-element-hero data-display="standard" data-theme="dark" data-animation>
  <img slot="image" src="/hero.jpg" alt="" />
  <h1 slot="headline">Fearless Ideas Start Here</h1>
</umd-element-hero>

<!-- Only use overlay when an overlay panel effect is specifically needed -->
<umd-element-hero data-display="overlay" data-theme="dark">
  <img slot="image" src="/hero.jpg" alt="" />
  <h1 slot="headline">Fearless Ideas Start Here</h1>
</umd-element-hero>
```

### When to pull body text and CTAs OUT of the hero

Put body copy and CTA rows in a separate `umd-element-section-intro` directly below the hero (not in the hero's slots) when **any** of the following apply:

- The subhead is more than one line.
- The text has hierarchy (a separate title plus body copy plus tagline).
- There are more than 2 CTAs.

Stuffing all of that into the hero clutters the visual and crowds the page title. The hero should carry the page title + (optionally) one primary CTA. See `LAYOUT-PATTERNS.md` "Hero + section-intro split".

---

## 23. Hero section — when to add `umd-layout-vertical-landing`

Hero components manage their own internal spacing but produce no external bottom margin. Whether to add `umd-layout-vertical-landing` to the hero `<section>` depends entirely on what follows it.

**Add `umd-layout-vertical-landing`** when the section immediately after the hero has a light/white background (section intro, card grid, pathway, etc.) — the margin creates the expected breathing room between the hero and the next section.

**Omit `umd-layout-vertical-landing`** when a dark-background section immediately follows the hero. The margin would create a visible white gap between two dark elements. Instead, let the next section provide its own spacing (see §19).

```html
<!-- ✓ Light content follows — include the spacing -->
<section class="umd-layout-vertical-landing">
  <umd-element-hero data-theme="dark">...</umd-element-hero>
</section>
<section class="umd-layout-vertical-landing">
  <umd-element-section-intro>...</umd-element-section-intro>
</section>

<!-- ✓ Dark section follows — omit spacing on hero, keep it on the dark section -->
<section>
  <umd-element-hero data-theme="dark">...</umd-element-hero>
</section>
<section class="umd-layout-background-full-dark umd-layout-vertical-landing">
  ...
</section>
```

---

## 24. Pathway section padding — only when on a dark/colored band

Pathway components do not provide internal top/bottom breathing room. **However, `umd-layout-vertical-landing` already provides the section-level rhythm** that pathways need when they sit on the page's default background. Don't double up.

**Rule:**

- **Default (light page background):** Wrap the pathway in a `<section class="umd-layout-vertical-landing">` and **do not** add inline `padding: 80px 0`. The vertical-landing margin handles spacing.
- **Dark or colored band:** When the pathway sits inside a section with its own background (e.g. `background: #000`, `umd-layout-background-full-dark`), `umd-layout-vertical-landing` margins collapse against the band edges and the pathway looks flush against the colored boundary. Add `padding: 80px 0` to the section so the pathway has internal breathing room inside the band.

```html
<!-- ✓ Default — vertical-landing only, no inline padding -->
<section class="umd-layout-vertical-landing">
  <umd-element-pathway>
    ...
  </umd-element-pathway>
</section>

<!-- ✓ Dark band — inline 80px padding required -->
<section class="umd-layout-background-full-dark" style="padding: 80px 0;">
  <umd-element-pathway data-theme="dark">
    ...
  </umd-element-pathway>
</section>

<!-- ✗ Wrong — stacks vertical-landing margin AND 80px inline padding on a default-bg section -->
<section class="umd-layout-vertical-landing" style="padding: 80px 0;">
  <umd-element-pathway>...</umd-element-pathway>
</section>
```

This applies to: standard pathway (no `data-display`), `data-display="hero"`, `data-display="sticky"`.

**Overlay pathway (`data-display="overlay"`) is exempt** — it manages its own internal padding regardless of band background.

---

## 25. Logo images — always use local fallbacks

See **CLAUDE.md §Logos** for the header/footer fallback file paths. The core rule:

- **Footer logo:** Always use the local `../images/logos/footer-logo.svg`. Do not attempt external department logo URLs — they typically fail on the dark footer background (wrong color or hotlink-blocked).
- **Header logo:** A department-specific external logo is acceptable only when you have confirmed the URL is accessible and renders on a dark background. When in doubt, use the local fallback.

---

## 26. `umd-element-event` — promo and feature require deprecated `display` attribute

`umd-element-event` is the only component where `data-display="promo"` and `data-display="feature"` do not work. In the design system source, `isDisplay.promo` and `isDisplay.feature` check only the deprecated `display` attribute — not `data-display`. Using `data-display="promo"` fails silently and renders the default block card instead.

**Rule:** Use `display="promo"` and `display="feature"` (the deprecated attribute name) on `umd-element-event`. All other display variants on this component (`list`) and `data-display` on all other components work normally.

```html
<!-- ✓ Correct — uses deprecated display attribute for promo -->
<umd-element-event display="promo">
  <img slot="image" src="/event.jpg" alt="Event photo" />
  <h3 slot="headline"><a href="/events/symposium">Annual Symposium</a></h3>
  <time slot="start-date-iso" datetime="2026-05-01T09:00:00">May 1, 2026</time>
</umd-element-event>

<!-- ✗ Wrong — data-display="promo" silently renders as block card -->
<umd-element-event data-display="promo">
  <img slot="image" src="/event.jpg" alt="Event photo" />
  <h3 slot="headline"><a href="/events/symposium">Annual Symposium</a></h3>
  <time slot="start-date-iso" datetime="2026-05-01T09:00:00">May 1, 2026</time>
</umd-element-event>
```

The `promo` display renders text overlaid on the background image (overlay card style) — it requires `slot="image"`. The `feature` display uses a large date sign with an eyebrow ribbon.

Note: `data-display="list"` on `umd-element-event` works correctly with `data-display` (it has both old and new attribute support).

---

## 27. Carousel slot patterns — which card to use where

The carousel components do not enforce child types in the DS source — slots accept any block element. But the visual treatment of each carousel only fits certain cards. Use this matrix.

### `umd-element-carousel-cards` — built-in dark texture surface

The carousel ships its own dark SVG-textured background, so slotted cards must be designed for a dark surface.

**`slot="headline"` is functionally required.** The DS source marks it optional, but omitting it leaves the full-bleed dark carousel floating without section context on the page. Always include a headline.

**Not directly under a dark hero.** The carousel's dark textured surface, with only a breadcrumb between it and a dark hero, reads as one heavy black block at the top of the page. In that position use the thumbnail carousel (below), which is light, with a `umd-element-section-intro` above it carrying the headline and text. *House practice.*

**Preferred card type: `umd-element-card-overlay`** — image-driven overlay cards fit the dark texture naturally. `umd-element-card data-theme="dark"` is also valid when cards have substantive body copy beyond the headline, but overlay cards are the common production pattern.

| Card | When to use |
|---|---|
| `umd-element-card-overlay data-theme="dark"` | Image-overlay card. Use when each card is primarily image-driven (the common case). |
| `umd-element-card` with `data-theme="dark"` | Standard text + image card. Use only when cards have substantial body copy beyond the headline. |

Do **not** use light-theme standard cards — they render a white block on the dark texture.

**Section eyebrow / tagline:** There is no eyebrow slot on this component. To add a category label above the carousel's intro block, place a `umd-text-line-trailing` element in a horizontal wrapper (`umd-layout-space-horizontal-larger`) directly above the `umd-element-carousel-cards` in the page flow:

```html
<!-- ✓ Section eyebrow above the carousel (not a slot — page-level placement) -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-larger">
    <p class="umd-text-line-trailing"><span>Featured Stories</span></p>
  </div>
  <umd-element-carousel-cards>
    <h2 slot="headline">Campus News</h2>
    <p slot="text">The latest from across the University of Maryland.</p>
    <div slot="cards">…</div>
  </umd-element-carousel-cards>
</section>
```

```html
<!-- ✓ Standard dark cards — always include headline -->
<umd-element-carousel-cards>
  <h2 slot="headline">Resources</h2>
  <div slot="cards">
    <umd-element-card data-theme="dark" data-visual-image-aligned="true">
      <img slot="image" src="/img.jpg" alt="…" />
      <h3 slot="headline"><a href="/x">Title</a></h3>
      <p slot="text">Supporting copy.</p>
    </umd-element-card>
  </div>
</umd-element-carousel-cards>

<!-- ✓ Image-overlay cards (preferred) — always include headline -->
<umd-element-carousel-cards>
  <h2 slot="headline">Campus Stories</h2>
  <div slot="cards">
    <umd-element-card-overlay type="image" data-theme="dark">
      <img slot="image" src="/img.jpg" alt="…" />
      <h3 slot="headline"><a href="/x">Title</a></h3>
    </umd-element-card-overlay>
  </div>
</umd-element-carousel-cards>
```

### `umd-element-carousel-thumbnail` — transparent slot surface

The thumbnail carousel reads `data-thumbnail` from the **host element** of each block (not a child). The visible card sits on the carousel's own surface, so use card variants that don't paint their own background.

| Card | How |
|---|---|
| `umd-element-card` | Set `data-visual-transparent="true"`, `data-visual-image-aligned="true"`, and `data-thumbnail="<url>"` on the host. **This is the only sanctioned slide for thumbnail carousels.** |

**It works without images.** With no `data-thumbnail` and no `image` slot, the thumbnail strip doesn't render and the arrows page through the cards: four at a time at desktop width, one on mobile. A directory with no photography can use it (verified on 2.2.0, ClarkNet Departments & Institutes). The carousel has no headline slot, so put a section intro above it.

Do **not** use `umd-element-person-bio` — even for ambassador / people content. Use `umd-element-card` (with the attributes above) and put the person's name in `slot="headline"` and bio details in `slot="text"`. Do **not** use `umd-element-card-overlay` — overlay cards always render their own background, which conflicts with the carousel's surface.

```html
<umd-element-carousel-thumbnail>
  <div slot="blocks">
    <umd-element-card
      data-visual-transparent="true"
      data-visual-image-aligned="true"
      data-thumbnail="/portrait-thumb.jpg">
      <img slot="image" src="/portrait.jpg" alt="Person Name" />
      <p slot="headline">Person Name '00</p>
      <div slot="text"><p>Title or accomplishment</p></div>
    </umd-element-card>
  </div>
</umd-element-carousel-thumbnail>
```

### Other carousels

- `umd-element-carousel-image` / `-multiple-image`: slot accepts plain `<img>` elements only — alt text is enforced by a runtime warning. No card components.
- `umd-element-carousel-image-wide`: slot expects `<figure>` or `<div>` with an inner `<img>` plus `data-headline` / `data-text` divs for caption metadata. No card components.
- `umd-element-carousel` (base): generic — accepts any block. Use only when none of the specialized carousels fit.

---

## 28. Quote `data-display="featured"` — CTA placement

A CTA for the quote subject must use `slot="actions"` **inside** the component — not a sibling element after it. The component lays out actions as part of its internal text composition; siblings render outside the styled card and lose theme context.

The action slot also requires a `<div>` wrapper. A bare `<a slot="actions">` renders as unstyled plain text — `umd-element-call-to-action`'s styling targets a wrapped child link, not a slotted bare anchor.

```html
<!-- ✓ Correct — div wrapper around the CTA inside the actions slot -->
<umd-element-quote data-display="featured" data-theme="dark">
  <p slot="quote">Quote text.</p>
  <p slot="attribution">Person Name</p>
  <div slot="actions">
    <umd-element-call-to-action data-display="primary" data-theme="dark">
      <a href="/profile">Read More</a>
    </umd-element-call-to-action>
  </div>
</umd-element-quote>

<!-- ✗ Wrong — bare anchor in actions slot renders as plain text -->
<umd-element-quote data-display="featured">
  <p slot="quote">Quote text.</p>
  <a slot="actions" href="/profile">Read More</a>
</umd-element-quote>

<!-- ✗ Wrong — CTA placed as sibling, outside the quote card -->
<umd-element-quote data-display="featured">...</umd-element-quote>
<umd-element-call-to-action><a href="/profile">Read More</a></umd-element-call-to-action>
```

---

## 29. Footer visual variant — `slot="image"` requires non-empty `alt`

`umd-element-footer` with `data-display="visual"` renders a background image inside `.umd-footer-background-image-container`. The component reads both `src` and `alt` from the slotted image and **bails silently if `alt` is an empty string** — no fallback to the default UMD campus image, no warning. The visual layout still renders, but with no background image at all.

```html
<!-- ✓ Correct — non-empty alt, image renders -->
<umd-element-footer data-display="visual">
  <a slot="logo" href="/"><img src="../images/logos/footer-logo.svg" alt="University of Maryland" /></a>
  <img slot="image" src="../images/large/campus/footer-campus.jpg" alt="University of Maryland campus" />
</umd-element-footer>

<!-- ✗ Wrong — empty alt, background image silently dropped -->
<umd-element-footer data-display="visual">
  <a slot="logo" href="/"><img src="../images/logos/footer-logo.svg" alt="University of Maryland" /></a>
  <img slot="image" src="../images/large/campus/footer-campus.jpg" alt="" />
</umd-element-footer>
```

The visual variant renders only the logo + image. Do not slot contact info, address, or social links — they will not render. To include those, use `data-display="mega"` instead.

---

## 30. Standard cards default to `data-visual-image-aligned="true"`

`umd-element-card` should almost always carry `data-visual-image-aligned="true"`. The unaligned default lets each card's image render at its native aspect ratio, which produces a ragged top edge across the row and a visibly accidental layout. The aligned variant constrains all card images to a shared height and tightens the row.

```html
<!-- ✓ Default — aligned images, clean row -->
<umd-element-card data-visual-image-aligned="true">
  <img slot="image" src="/news.jpg" alt="" />
  <h3 slot="headline"><a href="/article">Headline</a></h3>
  <div slot="text"><p>Supporting copy.</p></div>
</umd-element-card>
```

Only omit `data-visual-image-aligned` when intentionally varying image heights for visual effect (e.g. masonry-adjacent layouts). Call that intent out explicitly when you do — it is the exception, not the default.

This default does not apply to:
- Cards inside `umd-element-carousel-thumbnail` — that pattern uses `data-visual-image-aligned="true"` for a different reason (see §27 thumbnail carousel pattern).
- `umd-element-card-overlay` — overlay cards composite text over a full-bleed image and have no separate image column to align.

---

## 31. Section-intro — text-only variant for body sentences

`umd-element-section-intro` has a built-in "text-only" treatment: when only `slot="text"` is provided (no `slot="headline"`), the component automatically renders the text larger and bolder. This is the right component for a long body sentence that functions as a section's lede with no separate title above it.

Use the text-only variant when:
- The section has a long body sentence (one paragraph, no heading) followed by CTAs.
- You're pulling a hero subhead into a separate section below the hero (see §22).
- The source page has body copy without a section title.

```html
<!-- ✓ Text-only — body renders larger/bolder automatically -->
<umd-element-section-intro>
  <div slot="text">
    <p>The lede paragraph that introduces the section.</p>
  </div>
  <div slot="actions">
    <umd-element-call-to-action data-display="primary">
      <a href="/">Primary CTA</a>
    </umd-element-call-to-action>
  </div>
</umd-element-section-intro>
```

Do **not** force a body sentence into `<h2 slot="headline">` to "fill" the headline slot — the headline-only treatment renders uppercase/bold/large-sans and over-emphasizes a sentence that's actually body copy.

---

## 32. Landing-page accordion stack

A vertical stack of `umd-element-accordion-item` siblings on a landing page uses two specific layout choices.

| Property | Value | Source |
|---|---|---|
| Horizontal wrap | `umd-layout-space-horizontal-small` (992px max-width) | — |
| Gap between items | 8px | shipped by `web-components.min.css`: `umd-element-accordion-item + umd-element-accordion-item { margin-top: 8px }` |

**This holds inside a sticky-columns static column too — do not wrap accordions in `umd-layout-grid-gap-stacked`.** §33 prescribes that wrapper for card lists and event lists in the static column, and it is easy to carry over to accordions by analogy. Doing so replaces the accordion's own 8px with the grid's much larger gap, and the stack stops reading as one control group.

```html
<!-- ✗ Wrong — the grid gap overrides the 8px the component already ships -->
<div slot="static-column">
  <div class="umd-layout-grid-gap-stacked">
    <umd-element-accordion-item>…</umd-element-accordion-item>
    <umd-element-accordion-item>…</umd-element-accordion-item>
  </div>
</div>

<!-- ✓ Right — accordions are direct children; the adjacent-sibling rule applies -->
<div slot="static-column">
  <umd-element-accordion-item>…</umd-element-accordion-item>
  <umd-element-accordion-item>…</umd-element-accordion-item>
</div>
```

Verified against the design system's own QA page
(`qa-designteam.umd-servd.com/components/accordion`): 8px between every item.

```html
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-small">
    <umd-element-accordion-item>
      <p slot="headline">Section A</p>
      <div slot="text">…</div>
    </umd-element-accordion-item>
    <umd-element-accordion-item>
      <p slot="headline">Section B</p>
      <div slot="text">…</div>
    </umd-element-accordion-item>
  </div>
</section>
```

Why narrow: accordion bodies are text-list-heavy and read better at a constrained measure. `-larger`/`-normal` produce overly wide rows that scan poorly. Why no gap wrapper: the upstream bundle already ships the 8px sibling margin (verified in `web-components.min.css`), so accordion items only need to be **adjacent siblings** — do **not** wrap them in a grid with `gap: var(--umd-space-min)`; the gap stacks with the built-in sibling margin and doubles the space to 16px. (An earlier revision of this section prescribed the grid-gap wrapper — that was wrong.) Do not use `umd-layout-grid-gap-stacked` (24px+) either; it also stacks with the sibling margin and puts too much air between collapsed headers.

### Exception: accordion inside `umd-element-sticky-columns`

When the accordion stack is in the `static-column` slot of a `umd-element-sticky-columns` layout (text lockup on the left, accordion on the right), the lock is controlled by the **sticky-columns host** (`umd-layout-space-horizontal-larger`). Do not add an additional `umd-layout-space-horizontal-small` wrapper around the accordion — the host lock already governs the section width.

---

## 33. Card list and event list — lock rules (landing pages)

These rules apply to landing pages only. Interior pages use their own layout widths and are not governed by these rules.

### Standalone (no sticky-columns)

Use `umd-layout-space-horizontal-small` (992px) as the wrapping lock:

```html
<!-- ✓ Card list — standalone -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-small">
    <umd-element-card data-display="list">…</umd-element-card>
    <umd-element-card data-display="list">…</umd-element-card>
  </div>
</section>

<!-- ✓ Event list — standalone -->
<section class="umd-layout-vertical-landing">
  <div class="umd-layout-space-horizontal-small">
    <umd-element-event data-display="list">…</umd-element-event>
    <umd-element-event data-display="list">…</umd-element-event>
  </div>
</section>
```

### Inside `umd-element-sticky-columns`

When a card list or event list occupies the `static-column` slot (with a text lockup in the sticky column, or an overlay/event feature card on either side), the lock is controlled by the **sticky-columns host** (`umd-layout-space-horizontal-larger`). Do not add a `umd-layout-space-horizontal-small` wrapper inside the slot.

```html
<!-- ✓ Card list in sticky-columns -->
<umd-element-sticky-columns
  class="umd-layout-space-horizontal-larger"
  data-layout-position="100px">
  <div slot="sticky-column">
    <h2 class="umd-sans-largest-uppercase mb-md">Section Heading</h2>
    <div class="umd-text-rich-advanced mb-sm"><p>Body copy.</p></div>
  </div>
  <div slot="static-column">
    <div class="umd-layout-grid-gap-stacked">
      <umd-element-card data-display="list">…</umd-element-card>
      <umd-element-card data-display="list">…</umd-element-card>
    </div>
  </div>
</umd-element-sticky-columns>
```

The same applies for `umd-element-event data-display="list"` in the static column.

| Component | Context | Lock |
|---|---|---|
| `umd-element-card data-display="list"` | Standalone | `umd-layout-space-horizontal-small` (992px) |
| `umd-element-card data-display="list"` | Inside `umd-element-sticky-columns` | `umd-layout-space-horizontal-larger` (1600px) via host |
| `umd-element-event data-display="list"` | Standalone | `umd-layout-space-horizontal-small` (992px) |
| `umd-element-event data-display="list"` | Inside `umd-element-sticky-columns` | `umd-layout-space-horizontal-larger` (1600px) via host |

---

## 34. Inline link styling — always use the gradient underline pattern

When writing page-built CSS for inline `<a>` links inside body copy, AI summaries, custom content divs, or any non-component text area, **never use `text-decoration: underline` or a custom `color`**. Always copy the `umd-text-rich-advanced a` gradient underline pattern from `LAYOUT-PATTERNS.md` (or from `styles/critical.css`):

```css
.your-container a {
  color: #000000;
  text-decoration: none;
  background-image: linear-gradient(#000000, #000000);
  position: relative;
  background-position: left calc(100% - 1px);
  background-repeat: no-repeat;
  background-size: 100% 1px;
  transition: color 0.5s, background-size 0.5s, background-image 0.5s, background-position 0.5s;
}
.your-container a:hover,
.your-container a:focus {
  background-image: linear-gradient(#E21833, #E21833);
}
```

For dark backgrounds, use white (`#ffffff`) instead of black, and gold (`#FFD200`) on hover — see `umd-text-rich-advanced-dark a` in `LAYOUT-PATTERNS.md`.

**Why:** `text-decoration: underline` renders the browser's default underline on top of the gradient and prevents the red hover animation from being visible. The design system never uses browser-native underlines for body links.

---

## 35. Slider/carousel horizontal overflow — use `body { overflow-x: clip }`

`umd-element-slider-events` and other carousel components expand beyond the viewport width during slide transitions, causing a horizontal scrollbar at the document level. `overflow: hidden` on the wrapping section alone is not sufficient.

**Use `overflow-x: clip` on `body`** — this is already included in `styles/critical.css` (section 21) and applied to every page via `TEMPLATE.html`. Do not add it inline to a page unless it is somehow missing from the inlined critical CSS.

**Why `clip` and not `hidden`:** `overflow-x: hidden` promotes the element to a scroll container, which breaks `animation-timeline: scroll()` (scroll-driven animations) and shifts `IntersectionObserver` offsets. `overflow-x: clip` suppresses the scroll without creating a scroll container.

---

## 36. Dark → light section transition gap

When `.umd-layout-background-full-dark` is immediately followed by a standard (light/white) section, the design requires 120px of white breathing room between them. This rule is already included in `styles/critical.css` (section 22) and applies automatically via the adjacent sibling selector:

```css
.umd-layout-background-full-dark + section:not(.umd-layout-background-full-dark) {
  margin-top: 120px;
}
```

The rule is conditional — a dark section followed by another dark section gets no extra gap (the selector only matches when the following sibling lacks the dark class). Do not add manual `margin-top` or `padding-top` to achieve this gap; the CSS rule handles it.

**Dark → dark is 160px, from padding alone.** Dark sections space themselves differently from light ones. A light section's gap is the single 120px `umd-layout-vertical-landing` margin; a dark section's room is its own `padding: 80px 0` (48px on mobile), and there is **no** larger desktop step — the CMS never applies one (`styles/critical.css` §4). So two stacked `umd-layout-background-full-dark` sections put 160px (80 + 80) between their content, which is the intended gap. The QA reference is `components/pathways`, "Overlay: White Theme": the white overlay pathway alone in one dark section, the following rich text in a second. Do not merge the two into one section with a `umd-layout-vertical-landing-child` wrapper to tighten or loosen the gap, and do not add padding to reach 120.

## 37. Checkbox / radio choice labels — bold by default

`base.min.css` sets a **global element rule** `label { font-weight: 700 }` (font-size 18px). So a bare `<label>` wrapping a checkbox/radio — e.g. a filter option row — renders its text **bold**, which reads as a heading and flattens the visual hierarchy between the group heading and its options.

The design system already ships the fix: **`.umd-field-checkbox-wrapper`** (and its alias `.umd-forms-choices-wrapper`) sets `font-weight: 400` plus the correct `display:inline-flex`, `gap`, color, and hover transition for a choice row. Use it on the label — do **not** hand-roll a page-level `font-weight` override.

```html
<!-- ✓ Normal-weight choice label; only the group heading stays bold -->
<label class="umd-field-checkbox-wrapper">
  <input type="checkbox" name="filters" value="major" />
  <span>Major <span class="umd-sans-smaller">(104)</span></span>
</label>

<!-- ✗ Wrong — inherits the global label{font-weight:700}; option text looks like a heading -->
<label><input type="checkbox" name="filters" value="major" /> <span>Major</span></label>
```

Same root cause as the eyebrow-color gotcha (§18): a global `base.min.css` element rule imposes a default you must counter with the intended DS class, not an inline style.

---

## 38. `slot="actions"` — default to a DS CTA; the slot styles nothing

Every component that accepts `slot="actions"` treats it as a **layout-only**
pass-through. The builders apply spacing and grid — `marginTop`, `maxWidth`,
`layout.grid.inline.tabletRows` — and never call `.styled()` on the contents.
Whatever you put in the slot brings its own styling, or renders as unstyled
body-weight text.

**Default to a DS CTA.** For this team's purposes `actions` almost always means
`umd-element-call-to-action` — `data-display="secondary"` for section-level
"view all" affordances, `data-display="primary"` for the main page action.
18 of the 27 components documenting the slot use exactly that.

```html
<!-- ✓ The normal case -->
<div slot="actions">
  <umd-element-call-to-action data-display="secondary">
    <a href="/events">View all events</a>
  </umd-element-call-to-action>
</div>
```

**In a card, the CTA is secondary.** A standard card (`umd-element-card`) or overlay card that carries an action uses `data-display="secondary"`, not `outline` or `primary`. The headline link is the card's main affordance; the secondary arrow link sits under the text without competing with it. Outline buttons in cards are non-standard (seen on ClarkNet). Overlay cards: see §16 for the full CTA pattern. *House practice.*

```html
<umd-element-card data-visual-image-aligned="true" data-visual-bordered="true">
  <p slot="headline"><a href="…">Zaratan HPC cluster</a></p>
  <div slot="text"><p>…</p></div>
  <div slot="actions">
    <umd-element-call-to-action data-display="secondary"><a href="…">Getting started</a></umd-element-call-to-action>
  </div>
</umd-element-card>
```

**But it is not always a CTA**, and that is by design — the slot is generic so
components can put other affordances there. Person components are the clearest
example: `umd-element-person` and friends style the actions container with
`layout.grid.inline.tabletRows`, which lays out a **row of contact affordances**
(email, phone, LinkedIn), not a single button. Alerts and quotes likewise use
plain links. Follow the component's registry example rather than forcing a CTA
into every `actions` slot.

**A bare `<a>` is legal but unstyled.** It renders at body weight with no button
treatment. Use it only when a plain text link is genuinely what the design calls
for — never as a shortcut for a CTA. This is the trap that produced the wrong
guidance previously recorded for `event-slider`: a bare `<a slot="actions">` in
an events slider looks like a missing style, because it is one.

**On dark backgrounds**, a CTA inside `actions` needs its own `data-theme="dark"`
— the host's theme does not propagate to slotted children (see §17's card note).

> Verified 2026-09-22 against components 2.0.0: `SlotNames.actions` in
> `packages/model/source/slots/mapping.ts` is `{ default: 'actions' }` — there is
> no CTA-specific slot variant on any component. Confirmed layout-only handling in
> `slider/events.ts` (`createActions`), `banner/promo.ts` (`createActions`) and
> `text-lockup/person.ts`.

---

## 39. Italic body copy renders at 400, not 300 — accepted limitation

Interstate ships **no light italic face**. The font-face set
(`packages/styles/source/typography/font-face/interstate.ts`) covers:

| Face | Weights | Style |
|---|---|---|
| `light` | 300 | normal |
| `regular` | 400–500 | normal |
| `italic` | **400–500** | italic |
| `boldItalic` | 600–700 | italic |

There is a 300 upright face but no 300 italic. So once body copy moved to 300,
`font-weight: 300` + `font-style: italic` has no face to bind to and falls back
to the nearest italic — the 400–500 one.

Measured, same string at 40px:

| Declaration | Rendered width |
|---|---|
| normal 300 | 381.13px |
| normal 400 | 396.64px |
| **italic 300** | **393.77px** |
| **italic 400** | **393.77px** |

Identical to the pixel. `getComputedStyle` reports `300`; the glyphs are 400.

**Consequence:** italic text sits visibly heavier than the upright copy around
it. This affects every italic in body copy — `<em>` and `<i>` inside rich text,
`.umd-text-caption-smaller-italic`, and anything else italicised at body weight.

**This is accepted, not a bug.** Decided 2026-09-22. Do not:

- "fix" it with a CSS override — there is no lighter italic face to reach
- report it as a regression when a computed style says 300 but the text looks 400
- add a synthetic-oblique workaround (`transform: skew`, `font-synthesis`), which
  degrades the letterforms worse than the weight mismatch does

Closing it properly requires licensing and shipping an Interstate Light Italic.
Until then, prefer non-italic emphasis in light body copy where the mismatch
would be conspicuous.

---

## 40. House class names — what the developer will ship

Every class a page defines for itself is a class a developer has to carry into
the CMS. If we write `cs-tile-abbr`, they must work out what it means, rename it
to their own convention, and update every reference. So house classes are named
the way the production sites already name theirs, and they need no translation.

### What production does

Measured on the CMS QA site (`qa-designteam.umd-servd.com`) and on Maryland
Today (`today.umd.edu`), which the same developer builds:

| Source | Classes outside the DS | Pattern |
|---|---|---|
| QA kitchen sink, interior sample | none, only DS classes and a few utilities | — |
| CMS shell | `umd-shell-nav-promo`, `umd-shell-nav-promo-headline`, `umd-shell-accordion-group` | `umd-shell-<component>-<part>` |
| Maryland Today | `umd-editorial-slider-feature`, `umd-editorial-slider-feature-headline`, `umd-editorial-grid-articles-two`, `umd-editorial-eyebrow-flag` | `umd-editorial-<component>-<part>` |
| Admissions live site | `<umd-admissions-resources>` | `umd-admissions-<component>` |

Every one is `umd-` + **site namespace** + **component** + optional **part**,
with full words joined by single hyphens. None uses BEM (`__` / `--`), and none
uses an abbreviated prefix.

### The rules

1. **Reuse before you invent.** Look in `styles/critical.css`, `registry/`, and
   the project's `OVERRIDES.md`. If the DS or the CMS shell already has a class
   for the thing, use its exact name, `umd-shell-*` included. Never rename a
   CMS class on its way into a prototype; `umd-nav-promo-title` for the CMS's
   `umd-shell-nav-promo-headline` is the failure this rule exists to stop.
2. **Format: `umd-<namespace>-<component>[-<part>]`.** The namespace is the
   project's site name as production uses it (`admissions`, `editorial`).
   Each project's `CLAUDE.md` states its namespace. The DS's own namespaces
   (`element`, `layout`, `text`, `sans`, `serif`, `animation`, `shell`, …)
   are never used for house classes.
3. **Full words only.** Write `description`, not `desc`; `number`, not `num`;
   `chevron`, not `chev`; `international`, not `intl`; `representatives`, not
   `reps`; `calendar`, not `cal`. The CMS's own `-img`, `-nav` and `-cta` are
   the only short forms allowed, because the CMS ships them.
4. **Name the component, not the page.** `umd-admissions-college-tile`, not
   `cs-tile`; `umd-admissions-application-step`, not `fa-step`. A component
   used on two pages gets one name. If two pages invented the same thing under
   different names (`programs-filters` / `cal-filters`, `sl-figure-square` /
   `intl-figure-square`), merge them into one.
5. **Hyphens only.** Use no `__` or `--` modifiers and no camelCase. A variant
   is just another part: `umd-admissions-figure-square`,
   `umd-admissions-filter-pill-selected`.
6. **State goes on attributes, not classes.** JS-toggled state uses `hidden`,
   `aria-expanded`, `aria-selected`, or the DS's `data-*` attributes, the same
   way the components themselves do. Use no `is-open` / `is-collapsed` / `open`.
7. **Utilities are not house classes.** The few Tailwind-style utilities the CMS
   itself emits (`text-black`, `relative`, `mr-auto`, `max-w-[800px]`, …) are
   fine as they are. Do not invent new ones.

### Checking

```bash
python3 page-builder/tools/check-class-names.py --namespace admissions pages/**/*.html
```

The script reports every house class (any class defined in the page's own
`<style>` blocks that `critical.css` does not ship) that breaks rule 2, 3, 5 or
6. Rules 1 and 4 need judgement and the script cannot check them. The
prototype access gate (`umd-gate*`) is exempt because it is page-builder
scaffolding that never reaches the CMS.

---

## 41. Prototype only what the CMS can emit

Migrated CMS content cannot carry a page-level CSS rule. A prototype that uses one to read better than the CMS output can is a false signal: it gets approved, and then cannot be built. Before adding a page-level rule to content that will migrate, check that the CMS can produce the same result. The zig-zag alternation in `LAYOUT-PATTERNS.md` is the worked example.

---

## 42. Footer links — use `aria-label`, not a visually hidden span

`umd-element-footer` does not render your contact links. It rebuilds each one: it reads the link's `href`, its `textContent` and its `aria-label`, and creates a new link from them (`elements/source/composite/footer/elements/main-section/row-logo/contact.ts`, `linkWithSpan`). `textContent` includes hidden text, so a screen-reader-only `<span class="sr-only">(opens in a new tab)</span>` becomes part of the visible link text. It fails silently: the markup looks right and the span is hidden in the light DOM.

The rebuilt links always get `target="_blank"`, whatever the original had. The `aria-label` is copied across, so it is the place for the full label.

Confirmed on clarknet.cool.umd.edu (3 December 2026), and in the source at web-components-library 2.1.0 and 2.2.0.

```html
<!-- ✓ Correct -->
<a href="https://example.umd.edu" target="_blank" rel="noopener"
   aria-label="Example office (opens in a new tab)">Example office</a>

<!-- ✗ Wrong — the hiding class is lost in the footer's shadow copy -->
<a href="https://example.umd.edu" target="_blank" rel="noopener">
  Example office <span class="sr-only">(opens in a new tab)</span>
</a>
```

Other components rebuild or clone slotted content too (the footer's social links are cloned). Check the rendered page for hidden text that shows.

---

## 43. Tabular person rows space themselves — no grid wrapper

`umd-element-person data-display="tabular"` rows are spaced by the design
system: each row after the first gets a 24px top margin, a 1px divider and 24px
top padding (`styles/source/web-components.ts`, `personTabular`, an
adjacent-sibling rule). They work like accordions (§32): put them in as direct
siblings.

A grid wrapper (`umd-layout-grid-gap-stacked` or any gap grid) adds its gap on
top of that margin, so each row gets up to 64px of space under its text and 24px
above the divider. It reads as an extra space at the bottom of every row. This
holds inside a sticky-columns static column too. *Defect.*

```html
<!-- ✗ Wrong — the grid gap stacks on the rows' own margin -->
<div slot="static-column">
  <div class="umd-layout-grid-gap-stacked">
    <umd-element-person data-display="tabular">…</umd-element-person>
    <umd-element-person data-display="tabular">…</umd-element-person>
  </div>
</div>

<!-- ✓ Right — direct siblings -->
<div slot="static-column">
  <umd-element-person data-display="tabular">…</umd-element-person>
  <umd-element-person data-display="tabular">…</umd-element-person>
</div>
```

**Block person cards with no portrait.** With no `image` slot, the default block
display draws a grey stock silhouette. A small featured set, such as three
leaders, keeps block cards in the bordered person grid
(`umd-layout-grid-border-three`, `umd-shell-person-grid-helper` on each card)
and asks for portraits. A long list with no photos takes tabular rows. *House
practice.*

> Verified 2026-12-08 against components 2.2.0, ClarkNet Senate.

