# Print and assemble

## Default files

- [Universal 3MF](assets/downloads/FM1.3mf) contains both shell halves.
- Print one [upper shell with integrated rear ports](assets/downloads/top.stl) and one [base](assets/downloads/base.stl) if you use the STL files.
- Print four copies of the [optional foot STL](assets/downloads/foot.stl) on a separate TPU plate, with the wide face on the bed. Bond that face into the four recesses in the base.
- The [A4 fit template](assets/downloads/FM1.svg) shows the front and rear openings and screw centers at 1:1 scale.
- The [profile JSON](assets/downloads/profile.json) contains the dimensions used for these files.

## Check the fit and print

1. Print the fit template at **100% / Actual Size** and check its 50 mm scale bar. Compare the panel openings and six screw centers with your unit.
2. Check the rear openings on the template against the ports and power switch. Dry-fit the PCB in the upper shell before closing the case.
3. Verify bed placement and supports for your printer. The default universal layout covers about 161.5 × 200 mm before margins. Review supports under the recessed base and speaker grille, and inspect bridges around the glass recess and rear port openings.
4. Check the speaker and battery clearances before closing the shell. See the [fit and measurement guide on GitHub](https://github.com/ekim-pl/fm1-recase/blob/main/FIT.md) for the PCB, screws, battery, speaker and base.

## Export a custom project

In Case Studio, open **Print files** and select **3MF project**. Choose **Universal** for a generic 3MF, or use **Printer & slicer** and **Material** to build a project with a printer preset. Both exports contain the upper shell and base on one plate.

- **OrcaSlicer** supports Generic Marlin, Anycubic Kobra S1, Snapmaker U1 and Snapmaker Artisan.
- **Snapmaker Orca** supports Snapmaker U1 and Snapmaker Artisan.
- **Anycubic Slicer Next** supports Anycubic Kobra S1.

The Docker image includes these slicers. A host installation lists a target when the corresponding slicer and stock presets are available. Printer profiles support PLA and PETG for a 0.4 mm nozzle. Open the unsliced 3MF in its slicer, review the layer preview and export G-code there. For a reproducible build, download the ZIP with the corresponding CAD source, profile, template and print files, including the optional TPU foot STL.
