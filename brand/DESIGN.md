# Design System: Pass Your Louisiana Contractor Exam ("Exam Shelf")

## 1. Visual Theme & Atmosphere
A warm, gallery-airy bookshop on paper. The home page is one interactive shelf: twelve real Louisiana study packages drawn as CSS 3D hardcovers orbit the headline, tilt with the cursor, can be thrown and spring back, and open into a focus view with price and Buy now. Inner pages are quiet reading pages on the same paper, with a sticky route-to-license sidebar. Density 4 (balanced), variance 6 (offset hero, asymmetric sidebars), motion 7 on the home page and 3 elsewhere. It must not resemble the other Pass Your sites: no navy and orange storefront, no river green, no dark Apple-style night, no forest and mustard, no glass water.

## 2. Color Palette & Roles
- **Paper** (#F4F1EA): page ground on every page, with a fixed warm grain at 33% multiply
- **Card** (#FBFAF6): cards, takeaways, dropdowns
- **Ink** (#141414): text, primary buttons, route card, footer (never pure black)
- **Mute** (#6B675F): metadata, labels, secondary text
- **Line** (rgba(20,20,20,.11)): hairlines and borders
- **Bronze** (#8A5A1C): the single accent for step numbers, links in sources, focus rings
- **Shelf green** (#1F7A4D): "On your shelf" confirmed state only
- **Book covers**: each license group has a cover colour (navy #1F3A5F, brick #B5462E, moss #5F7334, teal #2F6F6A, coral #E98A5C, plum #3B2F63, amber #F2B134, charcoal #232326, ice #CFE3EA, sand #E8D9C4, bone #ECEBE6). Covers are the only saturated colour on the page.

## 3. Typography Rules
- **Display:** Familjen Grotesk 500 to 700, tight tracking (-0.03em to -0.045em), line height 1 to 1.06. Hero 40 to 88px fluid.
- **Body:** Geist 400 to 600, 16.5px, line height 1.6, max about 66 characters.
- **Labels:** Geist 600, 12 to 13px, uppercase with 0.12em tracking, used for kickers and table heads only.
- **Banned:** Inter, Montserrat, Poppins, Fraunces, Inter Tight (all used on sister sites), generic serifs.

## 4. Component Stylings
- **Buttons:** pill, 46px tall (38px small), Ink fill with white text, ghost variant with a 1px ink border. Arrow icon rotates -45deg on hover. 1px push on active. No glow.
- **Book (3D):** front cover with hinge crease and moving soft-light sheen, first page, back, spine, fore-edge and top and bottom page stripes, blurred floor shadow. Cover shows "Louisiana", the format, the exam name and the group.
- **Cover tile (2D):** 110x146 rotated -4deg, used in page heads.
- **Cards:** 18 to 20px radius, hairline border, shadow only on hover lift.
- **Shelf:** "My Shelf" pill with count; dropdown lists items, total and one "Check out all" cart link. Fly-to-shelf arc animation on add.
- **FAQ:** details/summary rows with plus and minus, hairline separators.
- **Tables:** uppercase micro heads, hairline rows, bold numeric cells.

## 5. Layout Principles
Content max 1200px. Inner pages: page head with kicker, H1 and cover tile; then a two-column grid (content up to 760px, sticky 320px sidebar). Below 980px the sidebar stacks. Below 760px the hero orbit uses smaller books and a wider ring; the focus panel moves to the bottom.

## 6. Motion & Interaction
One requestAnimationFrame loop with spring physics (stiffness 90 to 170, damping 15 to 21, 4 substeps). Books orbit an arc-length-parameterised rounded rectangle, rise and shrink at the top centre to clear the logo, repel from the cursor, and morph between orbit and grid. Staggered intro burst. Everything else animates transform and opacity only. All motion stops under prefers-reduced-motion, which also starts the hero in grid layout. The loop pauses when the hero is off screen.

## 7. Anti-Patterns (Banned)
No emojis. No invented statistics or testimonials (every figure on the site is from the LSLBC, the statutes, the bulletins or the store). No 3-equal-card feature rows. No gradient text. No neon or purple glow. No inline scripts or iframes in served HTML (the pre-publish check blocks them); behaviour lives in assets/site.js. No text drawn only by JavaScript: the featured books are a real list in the HTML.
