# Configure the enclosure

1. Open **Dimensions** in Case Studio. Adjust the shell, TPU foot dimensions, battery, speaker, electronics or connectors for your FM-1.
2. Click **Rebuild preview**. In **Assembly**, inspect the complete FM-1 with its keys, buttons, knobs, and display. **Exploded** separates the two printed parts. **Interior** isolates the base, and **Upper shell** shows the top and the port openings. Drag or use the arrow keys to rotate in WebGL 2. The fallback renders show the default case.
3. Save your profile as JSON. Load a full or partial profile to reopen the variant. Missing fields take their default values. The display can switch to inches, while saved measurements and templates use millimeters.
4. Open **Print files**. Select **Run interference check** to check the two shell halves, optional feet, and simplified PCB, battery, and speaker volumes. Custom builds and interference checks can take several minutes.

The default body measures 161.5 × 96.5 × 18.7 mm, excluding the knobs. With the keys facing you, X increases to the right from the center, Y increases from the front toward the ports, and Z increases from the bottom rim.

## Shell artwork

1. In **Print files → Download format**, choose **Shell artwork · Textured OBJ (.zip)** or **Shell artwork · FullSpectrum U1 (.3mf)**. The FullSpectrum option appears when its CLI is available.
2. Choose **Upper shell** or **Recessed base** under **Edit and export**. Each half keeps its own artwork while the page is open.
3. Add a PNG, JPEG, or WebP up to 20 MiB. Choose **Face only** or **Face and sides**, then set the placement, scale, and offsets. Transparent areas take the background color. Two-color mode maps dark pixels and graphics to the chosen ink.
4. For the upper shell, choose **Outline** or **Studio** in **Panel graphics** to add knob labels and rings or dial marks and a name badge. **Save transparent PNG** exports just those graphics.

The native 3MF uses FullSpectrum 0.9.14 with the Snapmaker U1 0.4 mm preset and 0.20 mm layers. Choose PLA or PETG and set the colors for the loaded spools. Filament 1 is the background. Two-color mode uses filament 2 for dark areas, and full-color mode uses four filaments. Review the image map, tool assignments, and first layers in the matching FullSpectrum release.

For textured OBJ, extract the ZIP and open the OBJ at 100% in FullSpectrum with its MTL and PNG in the same folder. Import the material texture as an image map and assign the filaments. Both artwork formats contain a single shell half. Export the other half separately or use its standard print file. Keep the source image for further edits.

## Generate from the command line

```sh
python3 generate.py --profile export/profile.json --set dish=0.65 --out variant --check
```

Use `--set KEY=JSON` to override a profile value and `--openscad` to supply an absolute executable path when needed. Use a separate output directory to keep the default exports in `export/`.
