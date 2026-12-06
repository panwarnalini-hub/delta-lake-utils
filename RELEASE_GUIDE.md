# Delta Lake Utils 2.0.0 release procedure

## One-time PyPI Trusted Publisher setup

In the PyPI project settings for `delta-lake-utils`, add a Trusted Publisher with:

- Owner: `panwarnalini-hub`
- Repository: `delta-lake-utils`
- Workflow filename: `publish.yml`
- Environment: `pypi`

The GitHub workflow already requests `id-token: write` and targets the `pypi` environment. No long-lived PyPI API token should be added to GitHub secrets.

## Release steps after merge

1. Confirm the final PR CI is green, including Python 3.10–3.13 unit/build jobs and both Spark/Delta integration jobs.
2. Review the documented support boundary: the open-source Spark/Delta pairs are CI-tested; Databricks Runtime compatibility has not been certified. Validate the exact target DBR in a real workspace before claiming DBR support or deploying there.
3. Merge the 2.0.0 PR.
4. Create and publish a GitHub Release using tag `v2.0.0`.
5. The `publish.yml` workflow runs tests, builds wheel and sdist, checks distributions with Twine, installs/smoke-tests the wheel, then publishes through PyPI Trusted Publishing.
6. Verify `https://pypi.org/project/delta-lake-utils/2.0.0/` and install the published wheel in a clean environment.

Do not publish if the Trusted Publisher is not configured or any release gate is still open.
