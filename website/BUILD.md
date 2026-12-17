# <img src="assets/mark.svg" width="36" height="36" alt="" align="absmiddle"> Build the project website

The site uses the [ekiM Pages template](https://github.com/ekim-pl/pages-template). Edit the original English pages in [en/](en/) and the navigation and colors in [site.toml](site.toml).

## Languages

The globe in the header offers the same 19 languages as the FM1 Flasher site, including the English original. GTranslate checks the browser language on the first visit and remembers the selection across pages. Existing `pl/` URLs serve the English original and request Polish from the widget.

GTranslate loads from an external CDN. Translation can send page text to an external service. If the widget is unavailable, the English original remains readable and the browser’s Translate option may be available.

## Build locally

From the repository root, clone the template if you have access. Python 3.11+ is required for the site builder.

```sh
git clone git@github.com:ekim-pl/pages-template.git .ekim-pages
git -C .ekim-pages checkout --detach "$(cat website/template-version.txt)"
python3 -m pip install -r .ekim-pages/requirements.txt
bash website/build.sh
```

Open `build/pages/index.html` to preview the English site. Each build replaces the generated output and copies the tracked default print files and gallery images into it. Git ignores `build/pages/`. To use an existing checkout of the pinned template, pass its path as the first argument to `website/build.sh`. Pass a dedicated output directory as the second argument to build elsewhere.

## Build in GitHub Actions

The **GitHub Pages** workflow builds the site on pushes to `main` that change the website, default exports, CAD renders, or workflow. You can also run it manually from `main`.

The build uses the `PAGES_TEMPLATE_SSH_KEY` repository secret to read the pinned revision of the private template. With **GitHub Actions** selected as the source in **Settings → Pages**, the workflow publishes each successful build. The generated site is available as a workflow artifact even when Pages is disabled. [GitHub Pages publishing settings](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
