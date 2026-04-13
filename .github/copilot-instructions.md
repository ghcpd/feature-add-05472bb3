# Workflow

The environment variable `DEPS_IMAGE` contains the Docker image with all dependencies pre-installed.
**All project code and tests MUST run inside this container:**

```bash
docker run --rm -v "$(pwd):/repo" -w /repo "$DEPS_IMAGE" python3 -m pytest tests/test_colortable.py::TestColorTableRendering::test_color_table_rendering[False-True] tests/test_colortable.py::TestColorTableRendering::test_color_table_rendering[True-False] tests/test_colortable.py::TestColorTableRendering::test_color_table_rendering[True-True0] tests/test_colortable.py::TestColorTableRendering::test_color_table_rendering[True-True1] -xvs
```

Do NOT `pip install` on the host — the container already has everything.
Make sure all tests passed after making changes.
