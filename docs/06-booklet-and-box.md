# 6. The booklet and the box

Order both the same week you order bricks. Ours were ordered Nov 27 and arrived Dec 9 to 10, about two weeks door to door with standard shipping.

## Instruction booklet: Vistaprint

| | What we did |
|---|---|
| Product | Vistaprint **Saddle-Stitch Booklets**, quantity 1 |
| Page size | 8.5 x 11 in (US letter) |
| Source file | PDF from `lego/pdf_booklet.py` (reportlab): wordless steps, a parts callout per step, parts inventory pages |
| Cost | $34.99, less a 10% discount, plus $7.99 shipping and tax: **$42.10** |
| Ordered → delivered | Nov 27 → Dec 9 |

Steers:
- **Page count must be a multiple of 4.** Saddle stitch is folded sheets. Pad with a parts inventory, a "meet the cast" page or a blank notes page rather than a random blank.
- **Bleed and safe zone.** Anything printed to the edge needs to extend past the trim; keep text and step numbers well inside it. Use the template sizes Vistaprint shows on the upload page and check their preview of every page.
- **Make the cover a piece of art,** not a screenshot of the model. Keep it in the same look as the box.
- **Wordless steps,** LEGO style: new parts in full colour, earlier parts faded, a parts callout box per step with "2x" counts.
- **Proof every page** in their viewer before paying. Look for cut-off callouts at the edges.

## The box: UPrinting mailer box

| | What we did |
|---|---|
| Product | UPrinting **Mailer Boxes** |
| Size (L x W x D) | **14 x 10 x 4 in** |
| Material | Standard White with Matte Ink (HD Print) |
| Printed sides | Outside only |
| Quantity | 1 |
| Production | Express (4 business days) |
| Proofing | Proof waived |
| Cost | $19.95 plus $10.07 shipping and $1.99 tax: **$32.01** |
| Ordered → delivered | Nov 27 → by Dec 9 |

Steers:
- **Get their dieline first** (the flat template for your box size). Design every panel on it: lid, front, sides, back, inside flaps. Our flat sheet was about 33.7 x 32.8 in. See `images/box_dieline_proof.png`.
- **Lid art at 400 PPI.** Our final lid art was **5800 x 4172 px, which is 14.50 x 10.43 in at 400 PPI**. That's the lid plus bleed. Our concept art came out of the image model at 1106 x 1422 px, so plan to upscale.
- **Text in the art comes out garbled.** Image models misspell. Set the title, piece count, age badge and "For ..." line as real text on top of the art, not inside the generated image.
- **Finish the art before you pay.** We paid, then finished a sharper cover. Swapping it meant emailing support with the new file and asking them to keep the placement. They did, and their file check came back fine a few hours later. Easier to just get it right first.
- **Proof waived is risky.** It saves days. It also means nobody catches a misplaced panel. Only waive it after you've checked their online preview of every panel yourself.
- **Make it look retail.** What sold it: set name with a subtitle ("Hogwarts Clock Tower Edition"), a piece-count badge, the hero art on the lid, the cast (minifig, dogs, fish) down the side, small window vignettes on the back, a short inside line ("Built with love · Christmas 2026").

Prompt templates for both are in [prompts/04-box-and-booklet-art.md](../prompts/04-box-and-booklet-art.md).
