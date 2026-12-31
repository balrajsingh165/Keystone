# Next vault version (notes, synthetic)

Product wants deposits to be locked for a period chosen at deposit time. The vault will
move behind a proxy so later changes do not need a migration.

- New field per saver: `unlockAt` (a timestamp).
- Suggested by the vendor: put `unlockAt` first in storage so it is easy to find, and
  reuse `VaultProxyAdmin.run` to set it for existing savers.
