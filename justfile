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
    # The template package-<language> makes packages/<language>/<name>.
    dir=packages/{{trim_start_match(template, 'package-')}}/{{name}}
    mkdir -p "$(dirname "$dir")"
    mkdir "$dir"
    cd "$dir"
    # Copier records the template path that it gets. The path from the new folder is correct in each clone.
    uvx copier copy --data template={{template}} --data name={{name}} {{copier_args}} "$(git rev-parse --show-cdup)" .
    uv lock
