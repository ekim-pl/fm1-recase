# <img src="assets/mark.svg" width="36" height="36" alt="" align="absmiddle"> Build the project website

The site uses the same [ekiM Pages template](https://github.com/ekim-pl/pages-template) as FM-1 Case 360. Edit the English pages in [en/](en/), the Polish pages in [pl/](pl/), and the navigation and colors in [site.toml](site.toml). English is served at the project URL and Polish at `pl/`. Keep matching filenames so the language switch opens the equivalent page. The build shares the default print files, CAD renders and poster across both languages.

## Build locally

From the repository root, clone the template if you have access. Python 3.11+ is required for the site builder.

```sh
git clone git@github.com:ekim-pl/pages-template.git .ekim-pages
git -C .ekim-pages checkout --detach "$(cat website/template-version.txt)"
python3 -m pip install -r .ekim-pages/requirements.txt
bash website/build.sh
```

Open `build/pages/index.html`. The output is ignored by Git. To use a template that you already cloned, pass its path as the first argument to `website/build.sh`.

## Build in GitHub Actions

The **GitHub Pages** workflow builds the site on pushes to `main` that change the website, default exports, CAD renders, or workflow. You can also run it manually from `main`.

The build uses the `PAGES_TEMPLATE_SSH_KEY` repository secret to read the pinned revision of the private template. With **GitHub Actions** selected as the source in **Settings → Pages**, the workflow publishes each successful build. The generated site is available as a workflow artifact even when Pages is disabled. [GitHub Pages publishing settings](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
