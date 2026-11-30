# design.md — UI/UX

## Principles
Mobile first, large touch targets (>=44px), icons + short text, language switcher always visible, no jargon, always show "possible diagnosis, consult your sericulture officer".
Reuse existing frontend/css/style.css and colour theme; add classes, don't restyle.

## detect.html (changes) [IMPLEMENTED: Phases 1, 2, 3]
1. Upload -> result (existing).
2. If Diseased: show **Possible disease card** immediately: name, score bar, up to 2 alternatives (chips), Precautions list, red disclaimer, "not confirmed".
3. Below: collapsible **Confirm with symptoms** (existing checklist, optional); button updates the card.
4. States: `retake` card (reasons + tips + Retake button), `not_silkworm` card (Choose another photo), 503 warning banner, loading spinner.
5. Healthy: unchanged.

## New pages/widgets
- Chat widget: floating button bottom-right, panel with suggestion chips, language follows app.
- Rearing guide tab: stage selector, timeline with Today marker, DO (green) / DON'T (red) lists, today's tasks.
- Market: forecast chart (plain canvas), "not enough price history" message.
- Outbreak: Leaflet map, colour intensity by count, dashboard alert strip.

## Copy rules
Short sentences; every string via t(key) with en/kn/hi; unverified content shows a small "Not expert-verified" tag.

## Accessibility
Contrast >=4.5:1, Kannada/Hindi fonts (Noto Sans Kannada/Devanagari fallback), no colour-only meaning.
