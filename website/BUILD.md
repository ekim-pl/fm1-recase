# Build the project website

The English site uses the same [ekiM Pages template](https://github.com/ekim-pl/pages-template) as FM-1 Case 360. Edit the pages in [en/](en/) and navigation or colors in [site.toml](site.toml). The site build copies the default print files and CAD renders from the repository.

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

Configure the repository secret `PAGES_TEMPLATE_SSH_KEY` with a read-only deploy key for the private template, as in FM-1 Case 360. Run the **GitHub Pages** workflow from `main` to get an artifact through GitHub Actions.

For a public site, first select **GitHub Actions** as the source in **Settings → Pages**, then run the workflow with **Publish to GitHub Pages** selected. Confirm the intended audience before enabling Pages. A site published from a personal repository can be public even when its source repository is private. [GitHub Pages publishing settings](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
