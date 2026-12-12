# Print and assemble

## Default files

- [Universal 3MF](assets/downloads/FM1.3mf) contains all seven parts.
- Print one [upper shell](assets/downloads/top.stl), one [base](assets/downloads/base.stl), one [rear insert](assets/downloads/ports.stl) and four copies of the [foot](assets/downloads/foot.stl) if you use the STL files.
- The [A4 fit template](assets/downloads/FM1.svg) shows the panel openings and screw centers at 1:1 scale.
- The [profile JSON](assets/downloads/profile.json) contains the dimensions used for these files.

## Check the fit and print

1. Print the fit template at **100% / Actual Size** and check its 50 mm scale bar. Compare the panel openings and six screw centers with your unit.
2. Print the rear insert first and check the openings against the ports and power switch.
3. Verify bed placement and supports for your printer. The default universal layout covers about 161.5 × 220.6 mm before margins. Review supports under the recessed base and speaker grille, and inspect bridges around the glass recess and rear guides.
4. Check the speaker and battery clearances before closing the shell. See the [fit and measurement guide on GitHub](https://github.com/ekim-pl/fm1-recase/blob/main/FIT.md) for the PCB, screws, battery, speaker and feet.

## Export a custom project

Choose **Universal** for a generic 3MF, or select a printer and material for a project with two plates. The first plate contains the shell and base. The second contains the rear insert and four feet.

- **OrcaSlicer** supports Generic Marlin, Anycubic Kobra S1, Snapmaker U1 and Snapmaker Artisan.
- **Snapmaker Orca** supports Snapmaker U1 and Snapmaker Artisan.
- **Anycubic Slicer Next** supports Anycubic Kobra S1.

The printer profiles support PLA and PETG for a 0.4 mm nozzle. Open the unsliced 3MF in its slicer, review the layer preview and export G-code there. For a reproducible build, download the ZIP with the corresponding CAD source, profile, template and print files.
