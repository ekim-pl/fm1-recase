# Configure the enclosure

1. Open **Dimensions** in Case Studio. Adjust the shell, feet, battery, speaker, electronics or connectors for your FM-1.
2. Click **Rebuild preview**. Use the assembly, exploded, interior, rear port and underside views to inspect the variant. Drag or use the arrow keys to rotate. WebGL 2 is required for the interactive model. The reference images show the default case.
3. Save your profile as JSON. Load a full or partial profile to reopen the variant. Missing fields take their default values. The display can switch to inches, while saved measurements and templates use millimeters.
4. Open **Print files**. Select **Run interference check** to check the shell, feet and simplified PCB, battery and speaker volumes. Custom builds and interference checks can take several minutes.

The default body measures 161.5 × 96.5 × 18.7 mm, excluding the knobs and feet. With the keys facing you, X increases to the right from the center, Y increases from the front toward the ports, and Z increases from the bottom rim without feet.

## Generate from the command line

```sh
python3 generate.py --profile export/profile.json --set dish=0.65 --out variant --check
```

Use `--set KEY=JSON` to override a profile value and `--openscad` to supply an absolute executable path when needed. Use a separate output directory to keep the default exports in `export/`.
