# Agent instructions

The conventions of this repository. The global instructions apply too, and this file does not repeat them.

## Layout

- Put each package in `packages/<language>/<name>/`.
- Put each analysis in `analysis/<name>/`.
- Put the template of each type in `templates/<type>/`.
- An asset is a folder that a template makes.

## Rules

- Write each commit as if the repository is public.
- Text files only: do not commit a build artifact, a figure or heavy data.
- An analysis is deterministic: the same commit makes the same outputs. Set the seed of each random number generator, and check each file from cloud storage against a recorded checksum.
- An analysis keeps its heavy inputs in `input/` and its outputs in `output/`, and git ignores the two folders. A script of the analysis makes each of these files again, or gets it from Cloudflare R2.
- When two analyses need the same code, move that code to a package.
- `just new <template> <name>` at the repository root makes an asset.
- An asset owns its settings and its recipes. Its files come from a [Copier](https://copier.readthedocs.io/) template, and it can change them.
- `just update` in an asset applies the later changes of its template. Solve a conflict as in a merge.
- An asset has a version in its `justfile`. A change to the asset needs a version higher than the version on the base branch, and `just pr <base>` in the asset checks this.
- An analysis is the exception: it has no version, and its commit identifies it.
- CI makes the tag `<asset path>/v<VERSION>` for each new version of an asset on `main`, for example `packages/python/<name>/v0.1.0`.
- CI makes the tag `v<N>` for each change of the templates on `main`. Copier takes the newest one as the version of the templates.
- A template gives its asset the recipes `init`, `verify` and `pr <base>`, because the root recipe `pr` runs them.
- A CI workflow runs `just` recipes only. Put the logic in a recipe, so that the same command runs on a workstation.
