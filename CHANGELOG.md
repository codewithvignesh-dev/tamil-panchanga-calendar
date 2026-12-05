# 1.0.0

- First stable release: daily Tamil solar date and Panchangam data, including
  sunrise-based tithi, paksha, vaara, nakshatra, yoga, and karana.
- Apply the local-sunset Sankranti cutoff and remove the 1900-2100 year limit.
- Add broad date continuity tests, Python-version CI, and automatic PyPI and
  GitHub release publishing for release commits.

# 0.2.0

- Corrected Tamil month boundaries using the local sunset cutoff; an ingress
  after sunset starts the new month on the following date.
- Removed the artificial 1900-2100 restriction from Tamil year-cycle
  calculations.
- Added sunrise-based daily Panchangam values, configurable coordinates,
  tests, CI, and a trusted-publishing PyPI workflow.
