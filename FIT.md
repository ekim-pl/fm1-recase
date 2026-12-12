# <img src="web/mark.svg" width="36" height="36" alt="" align="absmiddle"> FM-1 Recase fit guide

The default enclosure is a prototype for the original M-VAVE FM-1 electronics. The dimensions below describe the CAD profile. Verify them against your unit before assembly.

## Check the fit first

1. Print the [default A4 template](export/FM1.svg) at **100% / Actual Size** and measure the 50 mm scale bar. Export a fresh template from Case Studio if you change the dimensions.
2. Compare the panel openings and all six screw centers against your FM-1. Check component heights and cable routing with the shell open.
3. Print the [rear insert](export/ports.stl) first. Check each opening against its connector or switch before printing the top and base.

## Measurement reference

The body is **161.5 × 96.5 × 18.7 mm**, excluding the knobs and feet. With the keyboard facing you, X increases to the right from the center, Y increases from the front toward the ports, and Z increases from the bottom rim without feet. The rear view reverses X. Saved dimensions use millimeters.

| Area | Default profile and checks |
| --- | --- |
| PCB and screws | The board is estimated at 156.5 × 91.2 × 1.6 mm with its underside at Z = 10.5 mm. Check the six mounts, encoder heights, membrane travel, display glass and the components below the PCB. The board sits between the upper and lower posts. The pilot, through-hole and counterbore diameters are 1.65, 2.5 and 4.8 mm. Check screw length and engagement. |
| Rear insert | Each opening uses `[X, Z, width, height, radius]` with 0.25 mm clearance per side. Slide the insert into its guides with the PCB from below. Keep load off the power switch. The `fit` setting controls guide and rim clearances. |
| Speaker | The ring and two screw tabs replace the stock twist lock. The estimated 31.6 mm diameter, 7 mm tall basket leaves 0.4 mm to the PCB plane. Measure the mounting ears and wire routing. The tab pilots are approximately 1.6 mm deep. |
| Battery | The profile uses `[X, Y, width, depth, height]`. Include the wrapper, seams and leads in your measurements. The default 64 × 40 × 7.5 mm envelope and 0.25 mm tape leave 0.55 mm to the PCB plane. The guides allow 0.6 mm per side and leave the corners open for wires. Check alignment if the battery remains on the PCB, and disable the guides if needed. Verify that the shell closes without compressing the pack. |
| Base and feet | The 0.85 mm underside recess leaves 1.35 mm of material in the center. Each flat pad has a 14.1 mm diameter recess, 1 mm deep. A 13.6 × 3.75 mm foot with 0.15 mm adhesive protrudes 2.9 mm. Bond the flat wide face to the pad. The rear feet are inset to leave material around the screw heads. |

## Review the print

The default universal layout occupies about **161.5 × 220.6 mm** before margins. The base rests on its rim and foot pads, with the center starting 0.85 mm above the bed. Inspect supports under the recessed floor and grille, as well as bridges at the glass ledge and rear rails. Set the underside recess to 0 for a flat trial and check the front clips before assembly.

Print four copies of the foot if you use the individual STLs. Place the feet on a separate plate if using a flexible material.

The optional interference check compares static solids at a 0.01 mm numerical tolerance. It covers the enclosure, feet and simplified PCB, battery and speaker envelopes. Insertion paths, individual electronics, cables, fastener loads and clip flex require a physical fit check. A physical test print, complete minimum-wall analysis, independent self-intersection check and machine-specific slicing remain unverified.

## Measurement sources

The manufacturer lists 161.5 × 96.5 × 28.6 mm for the complete instrument. Body height, recess depth, mounting geometry and clearances are estimates. Panel dimensions draw on local FM-1 Case 360 measurements by ekiM, the Les Audio overlay, product photos and teardown photos. The split, guides and mounting features were designed for this printed shell.

- [M-VAVE FM-1](https://www.m-vave.com/product?id=fm-1)
- [FM-1 Case 360 by ekiM](https://github.com/ekim-pl/fm1-case360)
- [Les Audio overlay](https://les.audio/static/fm1/stock-skin.f67fb5cc71f4.pdf)
- [Front](https://www.m-vave.com/images/productInfo/fm-1-2.webp), [rear](https://www.m-vave.com/images/productInfo/fm-1-4.webp) and [bottom](https://www.m-vave.com/images/productInfo/fm-1-5.webp)
- [FM-1 teardown](https://fm1-dev.github.io/wiki/Teardown.html)
