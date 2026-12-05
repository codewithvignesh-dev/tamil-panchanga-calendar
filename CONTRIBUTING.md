# Contributing

Contributions to Tamil Panchanga Calendar are welcome.

## Set up the project

Use Python 3.10 or later:

```bash
git clone https://github.com/codewithvignesh-dev/tamil-panchanga-calendar.git
cd tamil-panchanga-calendar
python -m venv .venv
```

Activate the virtual environment, then install the project and test tools:

```bash
python -m pip install -e ".[test]"
```

Run the test suite before opening a pull request:

```bash
python -m pytest
```

## Propose a change

1. Open an issue for a bug or substantial feature so the expected behavior can
   be discussed first.
2. Create a branch and keep the change focused.
3. Add or update tests for behavior that changes, including a known date and
   location when changing astronomical calculations.
4. Update the README or API documentation when public behavior changes.
5. Run the tests and package checks (`python -m build` and
   `python -m twine check dist/*`).
6. Open a pull request describing the change, how it was tested, and any
   calculation convention or reference source used.

For calendar or Panchangam corrections, include the Gregorian date, location,
timezone, expected Tamil/Panchangam values, and the source of the expected
values. Different regional calendars can use different conventions, so this
information is necessary to reproduce and review a reported discrepancy.

## Releases

Maintainers can publish a release by merging/pushing a commit to `main` whose
commit message contains the word `release`. GitHub Actions runs the tests,
builds the distributions, checks them with Twine, publishes to PyPI using
trusted publishing (OIDC), and creates a GitHub Release with the built files.
The repository's PyPI trusted publisher must be configured for the `pypi`
GitHub Actions environment once before the first release. Update the project
version and changelog before creating a release commit.
