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

The [Pages workflow](../.github/workflows/pages.yml) deploys the two public
pages, stylesheet and domain configuration after checks pass on a push to
`main` or a manual run on `main`. Pull requests and release tags run checks
only. Follow the [release steps](../VERSIONING.md#publish-a-release) to
verify the archive, prompt and live pages.
