# Release checklist — v0.3.2

This is the first planned public release. The v0.3.1 lightweight app/installer was validated on two computers after installation of the correct Desktop Runtime; v0.3.2 updates the installer guidance/download link. The repository is a reorganized copy of the tested code, not a new binary build.

Before publishing:

- [ ] MIT license selected by project owner; confirm third-party redistribution permissions. Check third-party dependency notices/redistribution terms; the project license does not relicense third-party software. Review the project name and independent affiliation statement.
- [ ] Check the repository for private poll links, credentials, personal paths and test presentations. Keep generated binaries and local data out of Git.
- [ ] Build from a clean checkout following BUILD.md, including the source-built OXT. Verify .NET runtime download link remains suitable and test the installer and menu registration.
- [ ] Test live polling, multiple slides, resizing, dual-display positioning, shutdown, installation/uninstallation and runtime detection. Note exact versions tested; do not claim untested OS support. Test missing prerequisite on an independent computer when available.
- [ ] Include applicable third-party notices with distribution, and keep the installer unsigned status clear unless a legitimate signing process is added.
- [ ] Generate SHA-256 checksums of the actual release installer and any optional OXT asset:

```powershell
Get-FileHash .\InstallerOutput\DirectPollImpress-Setup-0.3.2-x64-Lightweight.exe -Algorithm SHA256
```

Run from `platforms/windows`. Put the digest in release notes or a `SHA256SUMS.txt` release asset; never copy a digest from a different build.

- [ ] Commit and push source to the public GitHub repository. Create a draft release with tag `v0.3.2` targeting the exact source commit. Attach the built `DirectPollImpress-Setup-0.3.2-x64-Lightweight.exe`, checksum file, applicable notices and optionally the menu-only OXT. GitHub generates source archives automatically; the installer must be uploaded separately to Releases, not committed to Git.
- [ ] Use the text in [v0.3.2 release notes](release-notes/v0.3.2.md), update the actual installer size and test status, then publish when ready. Linux is planned, not a downloadable release asset.

GitHub instructions: https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository

Future: automate release builds after the manual process is reproducible and tested. Keep version changes synchronized between installer, changelog, documentation, release tag and release asset name.
