# Publishing

## What is ready

- `dist/agent_dispatch_verify-0.1.0-py3-none-any.whl` (wheel)
- `dist/agent_dispatch_verify-0.1.0.tar.gz` (sdist)
- Both pass `twine check`; the wheel installs into a clean venv and the
  `agent-dispatch-verify` CLI runs the example round at 5/5.

Local use right now, no account needed:

```bash
pip install agent_dispatch_verify-0.1.0-py3-none-any.whl
agent-dispatch-verify verify examples/tasks.json --root examples/output
```

## PyPI (recommended: Trusted Publishing, no token to leak)

One-time owner steps (account + 2FA are done by the owner personally;
credentials never go through chat):

1. Register at https://pypi.org/account/register/ and enable 2FA.
2. PyPI → Your projects → Publishing → add a **pending publisher**:
   - PyPI project name: `agent-dispatch-verify`
   - Owner: `mcyy23633`
   - Repository: `agent-dispatch-verify`
   - Workflow: `publish-pypi.yml`
   - Environment: `pypi`
3. Push `.github/workflows/publish-pypi.yml` and `release.yml` to the repo
   (plus the updated `pyproject.toml` / `MANIFEST.in`).
4. Tag and push: `git tag v0.1.0 && git push origin v0.1.0`
   → GitHub Actions builds, checks, and publishes to PyPI via OIDC.
5. Afterwards anyone can `pip install agent-dispatch-verify`.

Alternative (manual token upload): owner creates a PyPI API token and stores
it via the secure credential card only, then
`twine upload dist/*`. Trusted Publishing is preferred because no
long-lived token exists.

Test first if desired: https://test.pypi.org with the same pending-publisher
flow, then repeat on real PyPI. Note the name is only guaranteed once the
first upload succeeds.

## GitHub Packages — not applicable to Python

GitHub Packages hosts npm, Docker/OCI, Maven, NuGet, and RubyGems; it has
**no PyPI registry**, so `pip install` cannot pull from it. The Python
equivalent on GitHub is a **Release with the wheel/sdist attached**
(`release.yml` does this on `v*` tags); users install with
`pip install https://github.com/mcyy23633/agent-dispatch-verify/releases/download/v0.1.0/agent_dispatch_verify-0.1.0-py3-none-any.whl`.

## Version bumps

Edit `version` in `pyproject.toml`, rebuild (`python -m build`),
`twine check dist/*`, tag `vX.Y.Z`, push the tag. PyPI never allows
re-uploading the same version.
