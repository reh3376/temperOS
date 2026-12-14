# Brand lettering

The wordmark is **drawn lettering, not a typeface**. The owner rejected the first set (Inter SemiBold as outlines) on 2026-12-13, and the lettering was redrawn as a rounded monoline set to match the stepped traces of the mark. No third-party font is used or shipped, so there is no font licence to keep.

- The set holds only the letters **t e m p r O S** (and **i d** for the identity icon). The generator is `images/tools/temperart/gen/letters.py`; `wordmark.py`, the icons and the web art all use it. Another name needs its letters drawn there first.
- The wordmark files are strokes with round caps, not text, so no font is needed to display them.
- Spacing was chosen by the owner on 2026-12-14 from samples: the letters of *temper* overlap, with the strokes meeting (a gap of -6.3 lettering units, the stroke being 11 wide), and *OS* sits against the *r* (a gap of -6.0). Between O and S the gap is 8. The values are in `PAIR` in `letters.py`.
- The *t* in the enterprise tier icon is lowercase at 60 % of the height of the capital *OS*.
- There is no brand text face for the web or for documents yet; the distribution's own UI font is a separate decision.
