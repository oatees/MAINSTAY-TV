---
name: MainStay TV
description: Street-authentic South African culture and music curation, one voice across social surfaces.
colors:
  ink: "#111827"
  paper: "#ffffff"
  signal-blue: "#2563eb"
  muted-slate: "#cbd5e1"
typography:
  display:
    fontFamily: "Archivo, sans-serif"
    fontSize: "140px"
    fontWeight: 900
    lineHeight: 0.87
    letterSpacing: "-0.045em"
  title:
    fontFamily: "Archivo, sans-serif"
    fontSize: "58px"
    fontWeight: 500
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  label:
    fontFamily: "Archivo, sans-serif"
    fontSize: "23px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.14em"
rounded:
  xs: "2px"
  sm: "3px"
spacing:
  md: "56px"
components:
  cta:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "36px 52px"
  series-tag:
    textColor: "{colors.paper}"
    rounded: "{rounded.xs}"
    padding: "0.72em 0.95em"
---

# Design System: MainStay TV

## Overview
**Creative North Star: "The Category Standard"**

MainStay TV's visual identity is the arrangement the category already ships, executed without compromise: real artist photography under a dark ink field, the track set in heavy white display type, and one unambiguous play action. The direction was chosen deliberately as the standing exit — convention is the commitment here, not a starting point to subvert. There is no irony, no smuggled quirk, and no attempt to look novel for its own sake. The craft bar is set by Spotify Wrapped, Boiler Room and OkayAfrica: confident type, authentic imagery, and editorial restraint.

The system is built for the formats the channel actually publishes to — TikTok, Instagram, WhatsApp and YouTube — and keeps one palette, one typeface and one component language across all four. What changes per surface is the canvas and the scale, never the identity. The photograph carries the emotion; the type carries the fact; the blue accent carries the signal.

**Key Characteristics:**
- Real artist photography only; no generated stand-ins or decorative gradients standing in for a subject.
- A dark ink field built from a scrim, so white type always has a legible ground.
- One accent — signal blue — used for the mark, the rule and the play icon.
- Heavy Archivo display with tight tracking, set against small widely-tracked labels.
- Bottom-anchored hero on portrait formats; a left-to-right type field on landscape.

## Colors
A four-colour system: deep ink ground, pure paper type and surfaces, one signal blue, and a blue-tinted slate for secondary copy. Secondary text is tinted from the ground's hue, never neutral gray.

### Primary
- **Ink** (#111827): The ground beneath every photograph and the field behind all type.
- **Paper** (#ffffff): Display type, labels, the CTA surface and the play-card background.
- **Signal Blue** (#2563eb): The brand square, the hero rule and the play triangle. The only accent; it does real signalling work.

### Neutral
- **Muted Slate** (#cbd5e1): Secondary meta and handle text on the dark field.
- **Hairline** (rgba(255, 255, 255, 0.42)): The border on the Weekly Top 3 tag.

**The One Accent Rule.** Blue appears only on the mark, the hero rule and the play icon. When a new element needs emphasis, it earns it through scale or weight, not a second colour.

## Typography
Archivo, self-hosted as a variable font (100–900), serves every role. It is a contemporary grotesk with enough weight range to move from a quiet label to a wall-scale display without changing families. The display face is set tight; the labels are set wide; the two never meet in the middle.

### Hierarchy
- **Display / Artist name** (weight 900, line-height 0.87, tracking -0.045em): Uppercase, bottom-anchored, the largest element on the card. Scales by format — 140px on TikTok, 116px on Instagram, 102px on WhatsApp, 88px on YouTube.
- **Title / Track name** (weight 500, line-height 1.15, tracking -0.02em): Quoted, sentence case, directly beneath the artist name.
- **Label / Brand and series** (weight 700–800, tracking 0.12–0.16em, uppercase): Small, wide, always at the top edge of the card.

**The Two Voices Rule.** Display is tight and heavy; labels are small and widely tracked. A label must never grow into a second headline.

## Layout
Portrait cards (TikTok 1080×1920, Instagram 1080×1350, WhatsApp 1080×1080) share one composition: brand lockup top-left, bordered series tag top-right, and a bottom-anchored hero containing rule, artist, track and action. Gutters scale with the canvas (76px down to 56px); the hero sits 150px to 82px above the bottom edge. The landscape YouTube card (1280×720) keeps the same content order but builds a left-to-right dark type field so the card reads at a 168×92px thumbnail. The hero is capped at 660px there; the photograph owns the right side.

## Elevation & Depth
No shadows. Depth comes entirely from tonal layering: a photograph under a bottom-weighted or left-weighted ink scrim. The scrim is the only depth device and it is structural — it guarantees legibility rather than decorating the card.

**Shadow Vocabulary:** none by design; use the scrim gradient instead.

## Shapes
Corners are nearly square — 3px on the CTA, 2px on the series tag and the brand mark. Nothing is a pill, nothing is heavily rounded. Borders are a single 1.5px hairline on the series tag only. The blue rule is a hard-edged rectangle; the play icon is a single filled triangle.

## Components
### Primary CTA
A white, near-square-cornered action with the play triangle on the left and the action named in uppercase. It is the only filled surface on the card and the only place where ink sits on paper.

### Series Tag
A hairline-bordered rectangle holding "Weekly Top 3" in wide tracked caps. It marks the ritual without becoming a headline.

### Brand Lockup
A small blue square followed by "MAINSTAY TV" in heavy tracked caps. One lockup, top-left, on every format.

## Do's and Don'ts
### Do:
- **Do** use real photography from `Content-data/`; copy the asset into the build folder, never move the original.
- **Do** keep the scrim between the photograph and every piece of type.
- **Do** name the action on the CTA and keep it as the only filled surface.
- **Do** scale the type ramp per format while keeping the palette and component language fixed.

### Don't:
- **Don't** add a second accent colour or let blue become decoration.
- **Don't** invent claims — availability, metrics, rankings or integrations — to fill space.
- **Don't** use a generated or stock face as a stand-in for an artist.
- **Don't** replace the category-standard composition with a novelty layout; convention is the commitment.
