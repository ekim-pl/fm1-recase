# FM-1 Recase · Fit guide

This is a printable prototype for the original FM-1 electronics. Verify the dimensions against your unit before assembly. Print FM1.svg at 100% on A4 paper and measure the 50 mm line. Match the panel openings and all six screw centers first.

## Reference dimensions

The body is 161.5 × 96.5 × 18.7 mm excluding knobs and feet. With the keyboard facing you, X runs right from the center, Y runs from the front toward the ports, and Z runs up from the bottom rim without feet. The rear view reverses X. All saved measurements use millimeters.

- PCB and screws. The assumed board measures 156.5 × 91.2 × 1.6 mm with its underside at Z = 10.5 mm. Check the six mounts, encoder heights, membrane travel, display glass and the parts under the board. The pilot, through hole and counterbore diameters are 1.65, 2.5 and 4.8 mm. Check the actual screw length and engagement. The board sits between the upper and lower posts.
- Rear insert. Test this small part first. Each opening uses [X, Z, width, height, radius]. Allow 0.25 mm per side by default. Slide the insert into its guides with the PCB from below. Avoid loading the power switch. The fit setting controls the guide and rim clearances.
- Speaker. The ring and two screw tabs replace the stock twist lock. The estimated 31.6 mm diameter, 7 mm tall basket leaves 0.4 mm to the PCB plane. Measure the ears and wire routing. The tab pilots are approximately 1.6 mm deep.
- Battery. The pack setting uses [X, Y, width, depth, height]. Include the wrapper, seams and leads in your measurements. The default 64 × 40 × 7.5 mm envelope and 0.25 mm tape leave 0.55 mm to the PCB plane. The guides allow 0.6 mm on each side and have open corners for wires. Use adhesive to retain the pack on the base. If the battery stays on the board, verify alignment or turn off positioning guides. The case must close without compressing the pack.
- Feet and base. The 0.85 mm underside recess leaves 1.35 mm of material in the center. Each flat pad has a 14.1 mm diameter recess 1 mm deep. A 13.6 × 3.75 mm foot with 0.15 mm adhesive protrudes 2.9 mm. Bond the flat wide face to the pad. The rear foot centers are slightly inset to leave material around the screw heads.

## Print review

The universal layout occupies about 161.5 × 220.6 mm before margins. Center the parts on your bed. The base rests on its rim and foot pads, with the center starting 0.85 mm above the bed. Review supports under the recessed floor and grille in the layer preview. Set the underside recess to 0 for a flat trial. Inspect bridges at the glass ledge and rear rails, and test the front clips. Print four feet if using the single foot STL. Separate the feet if using flexible material.

The optional interference check compares static solids at a 0.01 mm numerical tolerance. It covers the enclosure, feet and simplified PCB, battery and speaker envelopes. It cannot verify insertion paths, individual electronic components, cables, fastener loads, clip flex or physical fit. No physical test print, full minimum-wall analysis, independent self-intersection check or machine-specific slicing has been performed.

## Measurement sources

The manufacturer lists 161.5 × 96.5 × 28.6 mm for the complete instrument. Body height, recess depth, mounting geometry and clearances are estimates. Panel dimensions draw on local FM-1 Case 360 measurements by ekiM, the Les Audio overlay, product photos and teardown photos. The split, guides and mounting features were designed for this printed shell.

- [M-VAVE FM-1](https://www.m-vave.com/product?id=fm-1)
- [Case 360 by ekiM](https://github.com/ekim-pl/fm1-case360)
- [Les Audio overlay](https://les.audio/static/fm1/stock-skin.f67fb5cc71f4.pdf)
- [Front](https://www.m-vave.com/images/productInfo/fm-1-2.webp), [rear](https://www.m-vave.com/images/productInfo/fm-1-4.webp) and [bottom](https://www.m-vave.com/images/productInfo/fm-1-5.webp)
- [FM-1 teardown](https://fm1-dev.github.io/wiki/Teardown.html)
