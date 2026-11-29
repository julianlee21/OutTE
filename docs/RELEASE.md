# Release checklist

## Rights and license

The original OutTE code and examples are copyright Julian Lee and are
licensed under GPL-3.0-or-later. IDTxl includes the GPL v3 text and JIDT is
GPL v3 or later. The project installs those dependencies separately. If a
future release redistributes their code, binaries, or a combined binary,
address the corresponding source and notice obligations.

NumPy, SciPy, pandas, statsmodels and NetworkX have BSD-style licenses.
JPype is under Apache-2.0. The install script downloads Temurin separately
under the upstream OpenJDK terms with the Classpath Exception. Preserve
applicable upstream notices if redistribution is added later.

- Check that the release tree contains only the public implementation,
  generated examples, documentation, metadata and tests. Exclude locally
  installed runtimes, bio-data, dependency bundles, original article PDFs,
  logs, credentials, deployment paths and experimental results.
- Retain dependency and paper attribution in README and CITATION.cff.

References: [GNU license compatibility](https://www.gnu.org/licenses/license-compatibility.html),
[IDTxl license](https://github.com/pwollstadt/IDTxl/blob/v1.6.0/LICENSE),
[JIDT licensing](https://github.com/jlizier/jidt/tree/v1.6.1).

## GitHub, then Zenodo

1. Review the candidate locally. Repeat installation, tests and the SR
   example using a new environment. Verify the exact files intended to go
   into the archive.
2. After explicit approval to publish, review the existing private GitHub
   tree and enable the intended public visibility. Recheck GitHub's
   **Cite this repository** display before tagging.
3. Sign in to Zenodo with GitHub, enable the Zenodo GitHub integration
   for the approved public repository, and create a GitHub release tagged
   `v0.1.0` (or the approved version). Keep the tag, package version and
   citation version aligned.
4. Verify the deposited files, creator name, metadata, GPL identifier,
   PRE related identifier and software archive DOI on Zenodo. Add the
   verified software DOI to the project metadata for the appropriate
   subsequent commit. Keep the PRE DOI as preferred-citation. Use the
   version DOI when citing an exact implementation.

[GitHub guidance on citing repositories and Zenodo](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content)
