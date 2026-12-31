# The recipes of the repository. An asset has its own justfile.

# List the recipes
default:
    @just --list

# Make an asset from its template. Copier gets the other arguments
[arg('template', pattern='[a-z][a-z0-9]*(-[a-z0-9]+)*')]
[arg('name', pattern='[a-z][a-z0-9]*(-[a-z0-9]+)*')]
new template name *copier_args:
    #!/usr/bin/env sh
    set -eu
    if [ ! -d 'templates/{{template}}' ]; then echo 'error: templates/{{template}} does not exist' >&2; exit 1; fi
    case {{template}} in
        # The template package-<language> makes packages/<language>/<name>.
        package-*) dir=packages/{{trim_start_match(template, 'package-')}}/{{name}} ;;
        # Each other template makes <template>/<name>.
        *) dir={{template}}/{{name}} ;;
    esac
    mkdir -p "$(dirname "$dir")"
    mkdir "$dir"
    cd "$dir"
    # Copier records the template path that it gets. The path from the new folder is correct in each clone.
    uvx copier copy --data template={{template}} --data name={{name}} {{copier_args}} "$(git rev-parse --show-cdup)" .
    uv lock

# Run the checks of each asset and each template that changed against the base
[arg('base', pattern='[A-Za-z0-9][A-Za-z0-9._/-]*')]
pr base='origin/main':
    #!/usr/bin/env sh
    set -eu
    # The pattern of base keeps a quote out of this script.
    fork=$(git merge-base '{{base}}' HEAD)
    changed() {
        if ! git diff --quiet "$fork" -- "$@"; then return 0; fi
        # git diff does not show an untracked file.
        [ -n "$(git ls-files --others --exclude-standard -- "$@")" ]
    }
    # An asset is a folder that holds the answers file of Copier.
    for answers in $(git ls-files --cached --others --exclude-standard -- '*/.copier-answers.yml'); do
        if [ ! -e "$answers" ]; then continue; fi
        dir=$(dirname "$answers")
        if ! changed "$dir"; then continue; fi
        echo "check $dir"
        # UV_LOCKED makes the install fail on a stale uv.lock, which uv otherwise rewrites.
        (cd "$dir" && UV_LOCKED=1 just init pr '{{base}}')
    done
    if ! changed copier.yml templates; then exit 0; fi
    # A template is checked through an asset that it makes, in a temporary folder outside the repository.
    scratch=$(mktemp -d)
    trap 'rm -rf "$scratch"' EXIT
    for template in $(git ls-tree -d --name-only HEAD templates/); do
        name=$(basename "$template")
        echo "check $template"
        # --vcs-ref HEAD takes the template of this commit, not of the newest tag.
        uvx copier copy --quiet --vcs-ref HEAD --data "template=$name" --data name=template-check . "$scratch/$name"
        (cd "$scratch/$name" && just init verify)
    done

# Tag each asset version and each change of the templates that has no tag, then push the tags
tag:
    #!/usr/bin/env sh
    set -eu
    # An asset is a folder that holds the answers file of Copier.
    for answers in $(git ls-files -- '*/.copier-answers.yml'); do
        dir=$(dirname "$answers")
        # An asset with no version, such as an analysis, gets no tag.
        if ! grep -q '^VERSION := ' "$dir/justfile"; then continue; fi
        tag="$dir/v$(just --justfile "$dir/justfile" --evaluate VERSION)"
        if ! git rev-parse --quiet --verify "refs/tags/$tag" > /dev/null; then git tag "$tag"; fi
    done
    # Copier takes the newest tag of the form v<N> as the version of the templates.
    last=$(git tag --list 'v[0-9]*' --sort=-version:refname | head -n 1)
    if [ -z "$last" ] || ! git diff --quiet "$last" -- copier.yml templates; then
        version=$((${last#v} + 1))
        # An annotated tag, because Copier then records it and not an asset tag on the same commit.
        git tag --annotate --message "Templates version $version" "v$version"
    fi
    git push origin --tags
