# Agent instructions

The conventions of this repository. The global instructions apply too, and this file does not repeat them.

## Layout

- Put each package in `packages/<language>/<name>/`.
- Put each analysis in `analysis/<name>/`.
- Put the template of each type in `templates/<type>/`.
- Put a file that packages or analyses share at the repository root.

## Rules

- Write each commit as if the repository is public.
- Text files only: do not commit a build artifact, a figure or heavy data.
- An analysis is deterministic: the same commit makes the same outputs. Set the seed of each random number generator, and check each file from cloud storage against a recorded checksum.
- An analysis keeps its heavy inputs in `input/` and its outputs in `output/`, and git ignores the two folders. A script of the analysis makes each of these files again, or gets it from Cloudflare R2.
- When two analyses need the same code, move that code to a package.
- Share by reference, not by copy. A rule that a tool can read from the repository root is in one file there, and each package or analysis refers to that file. Do not copy a shared setting.
- The files that a package or an analysis must have of its own come from a [Copier](https://copier.readthedocs.io/) template. Copier applies a later change of the template.
- A change to a package needs a version higher than the version on the base branch. An analysis has no version.
