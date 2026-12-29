# Website files

Edit the landing page in [index.html](index.html) and shared styles in
[styles.css](styles.css). The specification uses [SPEC.md](../SPEC.md)
and [specification.template.html](specification.template.html). Regenerate
[specification.html](specification.html) from the repository root.

```sh
python3 scripts/render_specification.py
python3 scripts/render_specification.py --check
python3 -B -m unittest discover -s tests
```

The [Pages workflow](../.github/workflows/pages.yml) checks pull requests,
pushes to main and manual runs. Only a published stable release with a tag
matching [VERSION](../VERSION) deploys the two public pages, stylesheet
and domain configuration. Follow the [release steps](../VERSIONING.md#publish-a-release)
to verify the archive, prompt and live pages.
