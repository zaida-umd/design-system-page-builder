# Common mistakes on design system pages

A field guide to the mistakes that keep turning up on real UMD pages built with
the design system. It is ordered by **what you see on the page**, so you can go
from a symptom to its cause and fix. It is written for anyone building with the
design system, with or without an LLM, in this repo or outside it.

This file does not create rules. When an entry has a hard rule behind it, the
entry names it (`RULES.md §N`) and that rule is the authority. Design-judgment
entries are also checks in `/evaluate-design`. What this file adds is the
evidence: which mistakes happen in practice and how often.

## How to read the labels

Every entry carries one label. The label says how firmly the entry applies to
your page.

| Label | Meaning | Applies to |
|---|---|---|
| **Defect** | The page renders wrong, renders nothing, or fails silently | Every page |
| **Accessibility** | The page fails WCAG AA, which UMD pages must meet | Every page |
| **House practice** | How the UMD web team builds its own pages | The web team's pages. **For everyone else it is a suggestion** |

House practices are judgment, not correctness. A page that doesn't follow one
isn't broken, and the people who own a page may have good reasons to decide
differently. Each house entry says what the web team does and why, so you can
decide whether it fits your page. Defect and Accessibility entries say what to
fix.

If you build with an LLM, tell it which you want. The page builder reads a
`## Guidance level` section in the project's `CLAUDE.md` (`umd-web-services` or
`advisory`) and defaults to `advisory`. At `advisory` it follows house practices
for choices it makes itself, but it keeps the content and decisions you give it
and lists suggestions for you to accept or ignore. The page builder's
`CLAUDE.md`, "Guidance levels", has the details.

## Where the evidence comes from

Surveyed 3 December 2026, desktop width (1440px), live markup and computed
styles in headless Chromium. Mobile layout was not reviewed beyond a
horizontal-overflow check, which found none.

| Source | Pages | How it was built |
|---|---|---|
| [ClarkNet](https://clarknet.cool.umd.edu/) | Home, Getting Started | Hand-written markup, largely LLM-assisted. Full review in the [ClarkNet design review](https://claude.ai/artifact/XuAMU3JJCXW17LUrjEktZx) |
| Drupal sites on the `umd_terp` theme | 22 home pages, including [drupal.umd.edu](https://drupal.umd.edu/) | Editors place theme widgets and write the copy; the theme writes the markup |

The two sources fail in different ways, and that decides who can fix what.

- **Hand-built pages** (ClarkNet, prototypes, anything an LLM writes) fail on
  **markup**: invented attributes, styles that never reach a component, wrong
  width locks. These are covered in [Part 2](#part-2--markup-mistakes).
- **Drupal pages** almost never fail on markup, because the theme writes it.
  They fail on **composition and content**: which widgets go where, how many,
  and what goes in them. An editor can fix every Part 1 entry without a
  developer.

[Part 1](#part-1--composition-and-content) applies to both.

## The short checklist

Paste this into an LLM prompt, or run through it before publishing. Each line
links to its entry.

**Every page: Defect and Accessibility**

1. Every attribute is in the registry. ([2.1](#21-invented-or-inert-attributes))
2. Every link on the page is styled, including the utility nav, accordion bodies and footer. Hidden text stays hidden. ([2.2](#22-content-the-component-never-styles))
3. No grid or card row has items ending at different heights because of a missing layout class. ([1.5](#15-ragged-grids-and-orphan-items))
4. Every embed renders something. ([1.13](#113-embeds-that-render-empty))
5. No words baked into images, apart from logos. ([1.7](#17-text-icons-and-ads-baked-into-images))
6. No empty headings, and no bold paragraphs standing in for headings. ([1.10](#110-a-heading-outline-that-doesnt-outline))

**House practices: what the web team does, and a suggestion for everyone else**

7. The hero says what the page is for. Its eyebrow is not the parent unit's name, and its text is under ~200 characters. ([1.1](#11-the-hero-shows-the-org-chart-instead-of-a-message))
8. No row has more than 3 buttons, and only one of them is primary. ([1.2](#12-button-walls-stand-in-for-navigation))
9. No more than 2 pathways in a row. ([1.3](#13-pathways-stacked-into-a-long-zig-zag))
10. Pathways and cards hold a headline, a sentence or two and one action. ([1.4](#14-pathways-and-cards-stuffed-with-body-copy))
11. Every grid row is full. ([1.5](#15-ragged-grids-and-orphan-items))
12. Not every section is a card grid. ([1.6](#16-everything-is-a-card-grid))
13. No QR codes, and no line icons scaled up as card photos. ([1.7](#17-text-icons-and-ads-baked-into-images))
14. Body copy is left-aligned and no wider than about 80 characters a line. ([1.8](#18-long-centered-body-copy))
15. Each section heading sits with its content. ([1.9](#19-a-section-heading-stranded-from-its-content))
16. Headings form an outline: section headings `h2`, item titles `h3`, no skipped levels. ([1.10](#110-a-heading-outline-that-doesnt-outline))
17. Link text says where it goes. ([1.11](#111-vague-link-text))
18. Interior and reference pages use interior components. ([1.12](#112-landing-page-components-on-a-reference-page))
19. Width locks come from the lock table, not the section above. ([2.4](#24-wrong-width-locks))

---

## Part 1 — Composition and content

### 1.1 The hero shows the org chart instead of a message

**Label:** House practice

**What you see.** The eyebrow above the hero headline names the parent unit
("Division of Student Affairs", "University of Maryland", "A. James Clark School
of Engineering"). The headline repeats the office name that is already in the
header logo. Under it is a paragraph of mission-statement copy.

**How often.** 11 of 22 Drupal home pages use "Division of Student Affairs" as
the hero eyebrow. Four more hero texts run past 240 characters (Student Conduct
350, Merrill 326, Orientation 271, Dean of Students 241). ClarkNet's hero
eyebrow was 35 characters.

**Why it matters.** The logo already says who you are. The eyebrow is the
loudest small label on the page, and spending it on the org chart wastes it. It
is also longer than the 16 characters an eyebrow is designed for, so it wraps
at narrow widths. A long
hero paragraph sits over the photo, where text is hardest to read.

**What we do.**
- Leave the eyebrow empty unless there is a short category the reader needs
  (`RULES.md §13`). If showing the parent unit is a divisional standard, that
  is the division's decision to make. This is a suggestion to raise with them,
  not something to change on one site.
- Write the headline as what the reader gets ("Need help? Start with us." on
  Dean of Students is good). The office name can stay when it is the clearest
  thing to say.
- Keep hero text to one or two short lines. Move anything longer into an intro
  directly below the hero (`/evaluate-design` "Hero stuffing").

### 1.2 Button walls stand in for navigation

**Label:** House practice

**What you see.** A row, or several rows, of buttons right under the hero: some
red, some outlined, wrapping at uneven lengths.

**How often.** Terp Family has 11 in a row (4 primary, 7 outline), Dining 7,
Merrill and Student Conduct 4 each. Merrill also has a row of four outline
buttons used as topic tags, floating between two sections.

**Why it matters.** A button promises one important action. Eleven buttons
promise eleven, so none of them stands out, and the reader has to scan every
label. A row of four red primary buttons has no primary. These rows are usually
a list of links that didn't get a home.

**What we do.**
- At most one primary and two secondary buttons in a group.
- A list of destinations is navigation. Depending on how many there are and how
  much each needs explaining, use:
  - imageless link cards (`umd-element-card-overlay` with `slot="cta-icon"`),
    see `LAYOUT-PATTERNS.md` "Link Cards Grid";
  - rich-text link columns under short group headings. Careers' "Student
    Support" block does this well;
  - the site's own main navigation, if the links are evergreen.
- Group the links by audience or task before choosing a component. Terp
  Family's eleven buttons are three groups: family services, student support
  offices, and campus visits.

### 1.3 Pathways stacked into a long zig-zag

**Label:** House practice

**What you see.** Image left with text right, then text left with image right,
four, five or nine times down the page.

**How often.** Global FEWture has 9 pathways in a row, most of them news posts.
RecWell has 5, Terp Family 4, and Res Life, Sustainability and Orientation 3
each.

**Why it matters.** A pathway is a feature: one big image, one idea. Each
one is about a full screen tall, so five of them make the reader scroll five
screens to see five items that a grid would show at once. The alternation stops
feeling like rhythm after the second one.

**What we do.**
- No more than two pathways in a row. Put something lower-density between runs:
  a quote, a stat row, or a short intro (`/evaluate-design` "Palate
  cleansers").
- Parallel items, such as audiences, programs or facilities, belong in a card
  grid. RecWell's "Play / Get fit / Work with us" is a 3-up grid.
- News is time-sensitive. Use a news feed or article list, never a pathway per
  story (`/evaluate-design` "Feeds for time-sensitive").
- Use one pathway for the one thing the page most wants to feature.

### 1.4 Pathways and cards stuffed with body copy

**Label:** House practice

**What you see.** A pathway or card carrying several paragraphs, a bulleted
list, or a dense run of inline links ("Learn more about intramural sports, club
sports, and golf").

**How often.** Merrill's "Why Merrill?" pathway holds a five-item bulleted list
and two paragraphs. Global FEWture's pathways each run 6–10 lines of copy with
inline links. Student Conduct's cards carry inline links in their body text as
well as a CTA.

**Why it matters.** The component is built for a headline, a short
paragraph and one action. Long copy pushes the image out of balance, and inline
links compete with the component's own call to action.

**What we do.** Cut the component copy to one or two sentences and one action. Move
the detail onto the page it links to, or into a rich-text section
(`umd-text-rich-advanced`) beside or below it.

### 1.5 Ragged grids and orphan items

**Label:** House practice (orphan rows) · Defect (uneven heights on a hand-built grid)

**What you see.** A grid whose last row holds one card, or cards in the same row
that end at different heights.

**How often.** Student Conduct's ten cards in a 3-up grid leave one card alone
on the last row. Careers has 5 cards in 3 columns and 3 stats in 2 columns.
ClarkNet's four news items in a 3-up grid leave one orphan, and its four stat
cards were two heights.

**Why it matters.** The orphan reads as left over, and uneven bottoms make a
grid look unfinished.

**Fix.**
- *House practice:* match the count to the columns. Cut or merge an item, or change the grid:
  4 → 2-up or 4-up, 5 → a feature grid with a large lead card, 3 stats →
  3-up (`/evaluate-design` "Item count vs. column count").
- *Defect:* for equal heights, use `umd-layout-grid-child-fill-height` on
  hand-built grids (`RULES.md §9`). In Drupal, where the theme sets the grid,
  matching copy length across a row is a house practice.

### 1.6 Everything is a card grid

**Label:** House practice

**What you see.** Below the hero the page is one card grid, then another, all
in the same bordered card style.

**How often.** Counseling is a hero and 9 cards. Student Conduct is a hero, 4
buttons and 10 cards. ClarkNet's home page has three standard-card grids.

**Why it matters.** When every section is a grid, nothing on the page leads
and the reader has to read every card. This isn't always wrong. A task portal
can reasonably be mostly cards (ClarkNet's three grids were accepted for that
reason). But it should be decided, not just what came out.

**What we do.** Decide which group is most important and feature it. Render reference
content (deadlines, policies, contact lists) as lists, accordions or rich text
instead of cards (`/evaluate-design` "Card vs list" and "Card-grid budget").

### 1.7 Text, icons and ads baked into images

**Label:** Accessibility (words in images) · House practice (QR codes, icons as photos)

**What you see.** A sports ticket ad with its headline and "BUY NOW" in the
picture. Social media logos and QR codes as image files. Line-art icons
stretched to photo size as card images.

**How often.** Terp Family (ticket ad), Global FEWture (social logos and three
QR codes), Health Center (three line icons as card photos).

**Why it matters.** Text in an image can't be read by screen readers,
translated or searched, and it blurs or gets cropped at other sizes. An icon at
card-photo size looks like a placeholder. QR codes are for print; on a screen
the reader is already on the device a QR code would send them to.

**Fix.**
- *Accessibility:* put the words in live text: a banner promo or CTA for the
  ad, and the footer's social links or a plain list for social accounts.
  Logos are exempt.
- *House practice:* drop the QR codes. For cards with no photo, use imageless
  overlay cards or `umd-element-card-icon` rather than an icon scaled up to
  photo size.

### 1.8 Long centered body copy

**Label:** House practice

**What you see.** Several centered paragraphs running the full content width.

**How often.** Terp Family's two-paragraph intro, and its land acknowledgment,
which is centered and in italics.

**Why it matters.** With centered text every line starts somewhere
different, so readers lose their place at each line break. Past about 80
characters a line the eye loses the next line. Italic makes a long block harder
again.

**What we do.** Left-align anything over two lines. Hold body copy to a narrow lock
(`umd-layout-space-horizontal-smallest`, 800px). Centered
text is for short intros of a line or two.

### 1.9 A section heading stranded from its content

**Label:** House practice

**What you see.** A heading, then a large gap, then the cards it introduces.
The heading looks like it ends the section above.

**How often.** Both ClarkNet pages: "What do you need to do?" and "Your
checklist" each sit in their own section, 120px above their content.

**Why it matters.** Spacing is how readers group things. Equal space above
and below a heading makes it belong to neither section.

**What we do.** Put the heading and its content in the same section. On hand-built
pages, give the intro `umd-layout-vertical-landing-child` (`RULES.md §10`).

### 1.10 A heading outline that doesn't outline

**Label:** Accessibility (empty headings, bold text as headings) · House practice (heading levels)

**What you see.** Nothing, unless you use a screen reader or an outline tool.
Underneath: every card title is an `h2`, deadline dates are `h2`s, an `h2`
jumps straight to an `h6`, and some headings are empty.

**How often.** On 8 of the 9 Drupal home pages whose outlines were checked,
card and pathway titles are `h2`, the same level as the section headings above
them. Global FEWture's outline is an `h1` followed by a run of 16 `h2`s. Merrill's "Nov. 1" and "Jan. 15" are `h2`s. Careers jumps from `h2`
to `h6`. RecWell has two empty `h4`s. Some pages fake headings with a bold
paragraph.

**Why it matters.** Screen-reader users move through a page by its headings.
A flat outline gives them a list of 20 equal items with no structure. Empty
headings, and bold paragraphs used as headings, fail WCAG 1.3.1. Skipped
levels and a flat outline are not failures in themselves, but they make the
page harder to navigate.

**Fix.**
- *Accessibility:* remove empty headings, and use a real heading instead of a
  bold paragraph.
- *House practice:* one `h1`, the hero headline. Section headings are `h2`.
  Titles of cards, pathways or items *within* a section are `h3`.
- *House practice:* never pick a heading level for its size. If a date or
  label needs to look big, style it.
- In Drupal, the editor usually can't set the heading level a widget emits, so
  report a flat outline to the theme maintainers.

### 1.11 Vague link text

**Label:** House practice

**What you see.** "Click here to learn more about…", "Learn More", "Read More",
"View List", sometimes several on one page.

**How often.** 4 of 22 Drupal home pages have bare "Learn more" or "Click
here" links (Entomology 3, Student Conduct 2, Sustainability 2, FSL 1). Inline
"Click here" sentences also show up inside body copy (RecWell).

**Why it matters.** Screen-reader users often browse a list of the page's
links, and a list of five "Learn More"s tells them nothing. Sighted readers
scan for link text too. WCAG 2.4.4 lets the surrounding text explain a link,
so "Learn more" inside a card usually passes. This is a house practice, not a
failure.

**What we do.** Make the link text the destination: "Restorative justice process", not
"Learn More". If a design calls for a short visible label, put the full name in
`aria-label` (see the `aria-label` + `aria-hidden` pattern in `LAYOUT-PATTERNS.md`
"Link Cards Grid").

### 1.12 Landing-page components on a reference page

**Label:** House practice

**What you see.** A how-to or checklist page built like a mini home page:
section intros, a pathway, 120px gaps, and the actual checklist three sections
down.

**How often.** ClarkNet's Getting Started page.

**Why it matters.** A reference page is read, not browsed. Landing
components add height and ceremony between the reader and the content they
came for.

**What we do.** Put the main content first. Use plain headings, interior spacing and
rich text, and add section navigation where it helps (`RULES.md §21`). How
strict the interior layout should be is a per-site call. ClarkNet was asked to
lean interior without the full 800px lock.

### 1.13 Embeds that render empty

**Label:** Defect

**What you see.** A bordered box with nothing in it, usually beside "Connect
with us".

**How often.** Careers' "Connect with us" embed rendered as an empty box in
the survey's headless browser. Confirm it in a normal browser before treating
it as broken: some embeds refuse automated browsers.

**Why it matters.** An empty box looks broken. Third-party widgets
(social feeds, calendars, forms) break when the vendor changes something, and
nothing on the page reports it.

**Fix.** Check every embed after publishing, and again from time to time. For
social media, link to the accounts instead of embedding a feed.

### 1.14 Content that doesn't match the page's job

**Label:** House practice

**What you see.** Marketing stats on a staff tools page. News from a year ago
on a home page. Headings that switch between "Business tools" and "Business
Tools".

**How often.** ClarkNet's home page put enrollment counts and a ranking above
its main task grid, and listed news out of date order with two stale items.

**What we do.** Ask what the reader came to do, and put that first. Show a date on
anything time-sensitive and sort by it, or use a feed. Choose sentence case or
title case for headings and use it everywhere (`/evaluate-design` "Source
copy").

---

## Part 2 — Markup mistakes

These come from writing markup by hand, and LLMs make all of them. Drupal
editors can skip this part. Drupal developers maintaining the theme should not.

Most of this part can be checked automatically. `tools/check-markup.py` reads
a page and reports attributes and slots a component ignores, deprecated names
and classes, and markup that runs into a known design system bug. It needs only
the page's HTML, so it works on any page, not just ones built here. Give it a
file or a live URL:

```bash
python3 tools/check-markup.py page.html
python3 tools/check-markup.py https://example.umd.edu/
```

For a whole site, `--crawl N` follows the site's own links and checks up to N
pages. It groups the findings by issue, not by page. On a site where every page
comes from the same templates (Drupal, or a Next.js site such as ClarkNet), a
problem on 40 pages is one fix in one template:

```bash
python3 tools/check-markup.py --crawl 40 https://example.umd.edu/
```

A live URL is checked as the server sends it, before any script runs. That is
the markup the components receive, which is what these checks are about. A site
that builds its pages in the browser has almost nothing in that markup; check
its build output instead.

Only Python 3 is needed. The checker reads `registry/` and `tools/data/`, so a
plain clone works without the `design-system` submodule.

Some entries below are not author mistakes. The author did what the design
system's own docs show and hit a bug in the component: the breadcrumb, the
themed standard pathway, and the footer's contact links. Those are tracked in
`tools/data/ds-known-issues.json`, with the workaround to use until each fix
ships.

### 2.1 Invented or inert attributes

**Label:** Defect

**What you see.** Usually nothing, which is why this one gets through. The
attribute has no effect, so the author thinks it worked.

**Seen on ClarkNet:** `data-four-across` on a stat grid, which isn't a design
system attribute. `data-feature="animation"` on the hero, which does nothing.
`data-theme="light"` on a standard pathway, which is unimplemented
(`RULES.md §5`).

**Why LLMs do this.** They guess an API from the attribute names they have
seen, and the guess is plausible. Live UMD pages make it worse. The Drupal
theme still writes the older 1.x attributes (`type="default" theme="light"
data-animation="false"` on every hero surveyed), so a model that learns from
those pages learns an API the current components don't read.

**Fix.** Take every attribute from `registry/`, never from memory or from a
live page (`RULES.md §8`). Boolean visual attributes need the literal `="true"`
(`RULES.md §15b`). When an attribute seems to do nothing, check the
component's source before assuming it works.

### 2.2 Content the component never styles

**Label:** Defect

**What you see.** Browser-default blue, underlined links. Lists and paragraphs
with no spacing. Text that should be hidden shows up.

**Seen on ClarkNet:**
- Utility-nav links in default blue. The slot's shadow styles can't reach
  descendant `<a>` tags (`RULES.md §4`).
- Accordion checklist links in default blue, with unstyled lists. The accordion
  body was plain HTML, not wrapped in `umd-text-rich-advanced` (`RULES.md §18`).
- The footer showing "(opens in a new tab)" as visible text. The footer
  rebuilds each contact link from the original's text content, which includes
  the visually hidden span (`RULES.md §42`).

**Why it happens.** Web components render slotted content inside a shadow
root. Page CSS reaches only the slotted element itself, not its descendants.
Some slots are deliberately unstyled (the accordion's `text` slot), and some
components rebuild content from its text rather than displaying it (the
footer's contact links).

**Fix.**
- Wrap any free-form HTML you put inside a component in `umd-text-rich-advanced`
  (or `-dark`).
- Style the utility-nav anchors in the light DOM (`RULES.md §4`).
- For new-tab and other screen-reader-only labels inside the footer, put the
  full label in the link's `aria-label`. Don't rely on a visually hidden
  `<span>` (`RULES.md §42`).

### 2.3 Wrapping a component in another one

**Label:** Defect

**Seen on ClarkNet:** the header wrapped in `umd-element-navigation-sticky`.
The header has its own `sticky` attribute. The wrapper doubles the sticky
behavior and adds markup the developer will have to remove.

**Fix.** Use the component's own attribute before reaching for a wrapper
component (`RULES.md §4`, `§12`).

### 2.4 Wrong width locks

**Label:** House practice

**Seen on ClarkNet:** a banner promo locked at 1280px where the matrix calls
for 1600px, and a pathway wrapped in a horizontal lock it should not have.

**What we do.** Look up the component's lock in `RULES.md §12` (carousels and banner promos
have their own matrix there) instead of reusing the lock from the section
above.

### 2.5 Deprecated or made-up class names

**Label:** Defect (deprecated classes, which stop working when the alias is dropped) · House practice (naming your own)

**Seen on ClarkNet:** `umd-grid-gap-three`, which is deprecated
(`umd-layout-grid-gap-three` replaces it). It still works in 2.2.0, because the
styles package keeps emitting it as an alias. Also house classes like
`site-rt-h` and `<site-term>`.

**Fix.**
- *Defect:* use the class names in `styles/critical.css` and
  `LAYOUT-PATTERNS.md`. A deprecated alias works until the release that drops
  it, with no warning before then.
- *House practice:* name your own classes `umd-<namespace>-<component>` and
  check them with `tools/check-class-names.py` (`RULES.md §40`).

### 2.6 Small visual defects with known causes

**Label:** Defect

| Symptom | Cause | Rule |
|---|---|---|
| Rich-text heading renders gray (#454545), not black | `umd-sans-*` classes set no color | `RULES.md §18`: add `text-black` / `text-white` |
| Links show two underlines | Page CSS adds `text-decoration: underline` over the gradient underline | `RULES.md §34` |
| White strip between a black section and the black footer | Last block keeps its bottom margin | `RULES.md §19` |
| Stat label missing | Label not in `slot="text"` | `RULES.md §11` |
| Standard-pathway text panel floating on white | Dark/Maryland standard pathway with no dark wrapper | `RULES.md §5` |

---

## Working with an LLM

These habits prevented most of the mistakes above in this repo's own builds.

- **Tell it the guidance level.** Say whether the page should follow the web
  team's house practices strictly or treat them as suggestions (see "How to
  read the labels" above). Without that, the page builder treats them as
  suggestions.
- **Give it the registry, not a live page.** Live UMD pages are the worst
  reference: the Drupal theme writes legacy attributes, and hand-built pages
  carry every mistake in Part 2. Point the model at `registry/` and
  `RULES.md`.
- **Plan before writing markup.** Ask for a section-by-section plan (component,
  copy source, item count, grid shape) and check it against the short checklist
  above before any HTML. Most of Part 1 is cheaper to fix in a plan.
  `/plan-page` does this.
- **Run the markup checker.** `tools/check-markup.py` catches most of Part 2
  without a browser. Run it on every page an LLM writes; the build commands
  here already do.
- **Check the rendered page, not the source.** Part 2 mistakes look correct in
  the markup. Open the page and check computed styles: link colors, heading
  colors, card heights, hidden text. In the desktop app's browser pane,
  computed styles are more reliable than screenshots (see `CLAUDE.md`).
- **Ask it to count.** "How many buttons are in that row? How many pathways in
  a row? Does the last grid row fill?" Models are good at counting when asked
  and bad at noticing when not.

## Keeping this file current

Add an entry when a mistake shows up on **two or more** independent sites, or
once on a site with a written review. Give each entry a label, what you see, how
often it was seen (with dates), the fix (or "What we do" for a house
practice), and a pointer to the rule. Label an entry Defect or Accessibility
only when you can say what renders wrong or which WCAG criterion fails.
Anything else is a house practice. If a mistake
fails silently and has a mechanical fix, it belongs in `RULES.md` too. If it is
a judgment call, add a check to `/evaluate-design`. Re-run the survey before
quoting new counts. The numbers above are from 3 December 2026.
