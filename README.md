# fastverk bazel-registry

Bzlmod registry for fastverk Bazel modules.

The registry repo itself is public. It describes where to fetch each
module source tarball. Some module entries point at private GitHub
repos and require auth (covered below).

## Modules

This section is generated from local registry metadata and category
rules in tools/readme/categorization_rules.json.

<!-- BOTNOC:MODULES_TABLE -->
### Core

| Module | Latest | Repository |
|---|---|---|
| [`rules_agentic_ide`](https://github.com/tomato-bazel/rules_agentic_ide) | 0.0.4 | `tomato-bazel/rules_agentic_ide` |
| [`rules_lang`](https://github.com/tomato-bazel/rules_lang) | 0.11.0 | `tomato-bazel/rules_lang` |
| [`rules_lean`](https://github.com/tomato-bazel/rules_lean) | 0.10.0 | `tomato-bazel/rules_lean` |
| [`rules_spec`](https://github.com/fastverk/rules_spec) | 0.5.1 | `fastverk/rules_spec` |

### UI and Rendering

| Module | Latest | Repository |
|---|---|---|
| [`rules_storybook`](https://github.com/tomato-bazel/rules_storybook) | 0.2.0 | `tomato-bazel/rules_storybook` |
| [`rules_vite`](https://github.com/tomato-bazel/rules_vite) | 0.1.1 | `tomato-bazel/rules_vite` |
| [`rules_walkthrough`](https://github.com/tomato-bazel/rules_walkthrough) | 0.2.0 | `tomato-bazel/rules_walkthrough` |
| [`rules_web`](https://github.com/tomato-bazel/rules_web) | 0.0.1 | `tomato-bazel/rules_web` |

### Cloud and Infrastructure

| Module | Latest | Repository |
|---|---|---|
| [`rules_autoconf`](https://github.com/tomato-bazel/rules_autoconf) | 0.1.1 | `tomato-bazel/rules_autoconf` |
| [`rules_aws_workflows`](https://github.com/tomato-bazel/rules_aws_workflows) | 0.2.2 | `tomato-bazel/rules_aws_workflows` |
| [`rules_cloudformation`](https://github.com/tomato-bazel/rules_cloudformation) | 0.10.1 | `tomato-bazel/rules_cloudformation` |
| [`rules_github`](https://github.com/tomato-bazel/rules_github) | 0.1.2 | `tomato-bazel/rules_github` |
| [`rules_gitlab`](https://github.com/tomato-bazel/rules_gitlab) | 0.3.4 | `tomato-bazel/rules_gitlab` |
| [`rules_nextjs`](https://github.com/tomato-bazel/rules_nextjs) | 0.3.0 | `tomato-bazel/rules_nextjs` |
| [`rules_openapi`](https://github.com/tomato-bazel/rules_openapi) | 0.4.0 | `tomato-bazel/rules_openapi` |
| [`rules_postgres`](https://github.com/tomato-bazel/rules_postgres) | 0.13.0 | `tomato-bazel/rules_postgres` |
| [`rules_runpod`](https://github.com/tomato-bazel/rules_runpod) | 0.1.1 | `tomato-bazel/rules_runpod` |
| [`rules_tectonic`](https://github.com/tomato-bazel/rules_tectonic) | 0.2.0 | `tomato-bazel/rules_tectonic` |

### Data and Knowledge

| Module | Latest | Repository |
|---|---|---|
| [`rules_beam`](https://github.com/tomato-bazel/rules_beam) | 0.0.2 | `tomato-bazel/rules_beam` |
| [`rules_huggingface`](https://github.com/tomato-bazel/rules_huggingface) | 0.0.4 | `tomato-bazel/rules_huggingface` |
| [`rules_jena`](https://github.com/tomato-bazel/rules_jena) | 0.3.2 | `tomato-bazel/rules_jena` |
| [`rules_jsonschema`](https://github.com/tomato-bazel/rules_jsonschema) | 0.4.0 | `tomato-bazel/rules_jsonschema` |
| [`rules_puml`](https://github.com/tomato-bazel/rules_puml) | 0.0.2 | `tomato-bazel/rules_puml` |
| [`rules_rdf`](https://github.com/tomato-bazel/rules_rdf) | 0.4.0 | `tomato-bazel/rules_rdf` |
| [`rules_schema_org`](https://github.com/tomato-bazel/rules_schema_org) | 0.0.3 | `tomato-bazel/rules_schema_org` |

### Language and Build Tooling

| Module | Latest | Repository |
|---|---|---|
| [`rules_bibtex`](https://github.com/tomato-bazel/rules_bibtex) | 0.0.6 | `tomato-bazel/rules_bibtex` |
| [`rules_bun`](https://github.com/tomato-bazel/rules_bun) | 0.4.1 | `tomato-bazel/rules_bun` |
| [`rules_cc_cross`](https://github.com/tomato-bazel/rules_cc_cross) | 0.1.0 | `tomato-bazel/rules_cc_cross` |
| [`rules_chrome`](https://github.com/tomato-bazel/rules_chrome) | 0.1.1 | `tomato-bazel/rules_chrome` |
| [`rules_lora`](https://github.com/tomato-bazel/rules_lora) | 0.1.6 | `tomato-bazel/rules_lora` |
| [`rules_mdbook`](https://github.com/tomato-bazel/rules_mdbook) | 0.3.1 | `tomato-bazel/rules_mdbook` |
| [`rules_meson`](https://github.com/tomato-bazel/rules_meson) | 0.0.2 | `tomato-bazel/rules_meson` |
| [`rules_rust`](https://github.com/bazelbuild/rules_rust) | 0.76.2.tbzl.1 | `bazelbuild/rules_rust` |
| [`rules_ssh_tui`](https://github.com/tomato-bazel/rules_ssh_tui) | 0.0.5 | `tomato-bazel/rules_ssh_tui` |
| [`rules_uv`](https://github.com/tomato-bazel/rules_uv) | 0.7.4 | `tomato-bazel/rules_uv` |

### Uncategorized

| Module | Latest | Repository |
|---|---|---|
| [`botnoc`](https://github.com/fastverk/botnoc) | 0.1.0 | `fastverk/botnoc` |
| [`brand`](https://github.com/fastverk/brand) | 0.4.1 | `fastverk/brand` |
| [`brando`](https://github.com/mattmarshall/brando) | 0.5.0 | `mattmarshall/brando` |
| [`buildbarn`](https://github.com/fastverk/buildbarn) | 0.0.2 | `fastverk/buildbarn` |
| [`crova`](https://github.com/tomato-bazel/crova) | 0.0.5 | `tomato-bazel/crova` |
| [`decomposer`](https://github.com/fastverk/decomposer) | 0.0.1 | `fastverk/decomposer` |
| [`fastverk-app`](https://github.com/fastverk/fastverk-app) | 0.0.2 | `fastverk/fastverk-app` |
| [`fastverk_contracts`](https://github.com/fastverk/contracts) | 0.0.1 | `fastverk/contracts` |
| [`forge`](https://github.com/fastverk/platform) | 0.0.7 | `fastverk/platform` |
| [`fvkit`](https://github.com/fastverk/fvkit) | 0.0.9 | `fastverk/fvkit` |
| [`gate`](https://github.com/tomato-bazel/gate) | 0.0.1 | `tomato-bazel/gate` |
| [`meridian`](https://github.com/meridian-ux/meridian) | 0.25.1 | `meridian-ux/meridian` |
| [`meridian_chat`](https://github.com/meridian-ux/meridian-chat) | 0.1.0 | `meridian-ux/meridian-chat` |
| [`meridian_schemas`](https://github.com/meridian-ux/meridian-schemas) | 0.24.0 | `meridian-ux/meridian-schemas` |
| [`meridian_tui`](https://github.com/meridian-ux/meridian-tui) | 0.5.0 | `meridian-ux/meridian-tui` |
| [`meridian_uiview_core`](https://github.com/meridian-ux/meridian-uiview-core) | 0.6.0 | `meridian-ux/meridian-uiview-core` |
| [`meridian_web`](https://github.com/meridian-ux/meridian-web) | 0.12.0 | `meridian-ux/meridian-web` |
| [`pgast`](https://github.com/leangres/pgast) | 17.6.2 | `leangres/pgast` |
| [`pgcatalog`](https://github.com/leangres/pgcatalog) | 17.6.4 | `leangres/pgcatalog` |
| [`pgmigrate`](https://github.com/leangres/pgmigrate) | 17.6.3 | `leangres/pgmigrate` |
| [`pgquery`](https://github.com/leangres/pgquery) | 17.6.0 | `leangres/pgquery` |
| [`pinax`](https://github.com/fastverk/pinax) | 0.1.0 | `fastverk/pinax` |
| [`rules_aion`](https://gitlab.savvifi.com/aion/rules) | 0.7.3 | `gitlab.savvifi.com/aion/rules` |
| [`rules_aip`](https://github.com/tomato-bazel/rules_aip) | 0.3.1 | `tomato-bazel/rules_aip` |
| [`rules_astro`](https://github.com/tomato-bazel/rules_astro) | 0.0.1 | `tomato-bazel/rules_astro` |
| [`rules_brand`](https://github.com/mattmarshall/rules_brand) | 0.1.1 | `mattmarshall/rules_brand` |
| [`rules_cc_host`](https://github.com/tomato-bazel/rules_cc_host) | 0.1.0 | `tomato-bazel/rules_cc_host` |
| [`rules_ci`](https://github.com/tomato-bazel/rules_ci) | 0.3.0 | `tomato-bazel/rules_ci` |
| [`rules_docker_compose`](https://github.com/tomato-bazel/rules_docker_compose) | 0.2.6 | `tomato-bazel/rules_docker_compose` |
| [`rules_eslint`](https://github.com/tomato-bazel/rules_eslint) | 0.1.0 | `tomato-bazel/rules_eslint` |
| [`rules_fastverk`](https://github.com/tomato-bazel/rules_fastverk) | 0.0.3 | `tomato-bazel/rules_fastverk` |
| [`rules_fastverk_plugin`](https://github.com/tomato-bazel/rules_fastverk_plugin) | 0.0.1 | `tomato-bazel/rules_fastverk_plugin` |
| [`rules_graphviz`](https://github.com/tomato-bazel/rules_graphviz) | 0.2.0 | `tomato-bazel/rules_graphviz` |
| [`rules_helm`](https://github.com/tomato-bazel/rules_helm) | 0.2.0 | `tomato-bazel/rules_helm` |
| [`rules_k8s`](https://github.com/tomato-bazel/rules_k8s) | 0.0.3 | `tomato-bazel/rules_k8s` |
| [`rules_macvm`](https://github.com/tomato-bazel/rules_macvm) | 0.0.1 | `tomato-bazel/rules_macvm` |
| [`rules_markdown`](https://github.com/tomato-bazel/rules_markdown) | 0.0.3 | `tomato-bazel/rules_markdown` |
| [`rules_podman`](https://github.com/tomato-bazel/rules_podman) | 0.0.2 | `tomato-bazel/rules_podman` |
| [`rules_readme`](https://github.com/tomato-bazel/rules_readme) | 0.0.6 | `tomato-bazel/rules_readme` |
| [`rules_systemd`](https://github.com/tomato-bazel/rules_systemd) | 0.0.1 | `tomato-bazel/rules_systemd` |
| [`rules_tap`](https://github.com/tomato-bazel/rules_tap) | 0.0.3 | `tomato-bazel/rules_tap` |
| [`rules_tla`](https://github.com/tomato-bazel/rules_tla) | 0.2.0 | `tomato-bazel/rules_tla` |
| [`rules_tomato`](https://github.com/tomato-bazel/rules_tomato) | 0.1.2 | `tomato-bazel/rules_tomato` |
| [`rules_vscode`](https://github.com/tomato-bazel/rules_vscode) | 0.0.2 | `tomato-bazel/rules_vscode` |
| [`rules_xsd`](https://github.com/tomato-bazel/rules_xsd) | 0.0.1 | `tomato-bazel/rules_xsd` |
| [`service_finder`](https://github.com/fastverk/platform) | 0.0.1 | `fastverk/platform` |
| [`spec`](https://github.com/mattmarshall/spec) | 0.10.0 | `mattmarshall/spec` |
| [`sqlast`](https://github.com/leangres/sqlast) | 0.1.0 | `leangres/sqlast` |
| [`tomato_brand`](https://github.com/tomato-bazel/brand) | 0.0.1 | `tomato-bazel/brand` |
| [`tracker`](https://github.com/fastverk/platform) | 0.0.5 | `fastverk/platform` |
| [`vpn`](https://github.com/fastverk/vpn) | 0.0.1 | `fastverk/vpn` |
| [`walk_api`](https://github.com/fastverk/jortz) | 0.1.0 | `fastverk/jortz` |
| [`wave`](https://github.com/fastverk/platform) | 0.2.1 | `fastverk/platform` |

<!-- /BOTNOC:MODULES_TABLE -->

## Quick start

Add the registry chain to your consumer's .bazelrc:

```
common --registry=https://registry.tbzl.dev/
common --registry=https://bcr.bazel.build/
```

Put this registry before BCR so its entries win for overlapping module
names.

Then declare the dep in MODULE.bazel:

```python
bazel_dep(name = "rules_lora", version = "0.0.1")
```

That is it: no local_path_override needed. The registry resolves the
module's MODULE.bazel + source.json and Bazel fetches the tarball URL.

## Auth

For module entries that point at private GitHub repos, Bazel needs to
forward GitHub credentials when fetching. Two equivalent approaches:

### Option A: Bazel credential helper (recommended)

Project-local and does not pollute global state. Drop a small shell
script into your repo and reference it from .bazelrc. The canonical
implementation lives in
https://github.com/fastverk/rules_postgres/blob/main/tools/credhelper/gh-cred-helper.sh
and forwards gh auth token (or GITHUB_TOKEN / GH_TOKEN) as a bearer
header.

Wire it in .bazelrc:

```
common --credential_helper=*.github.com=%workspace%/tools/credhelper/gh-cred-helper.sh
common --credential_helper=github.com=%workspace%/tools/credhelper/gh-cred-helper.sh
common --credential_helper=raw.githubusercontent.com=%workspace%/tools/credhelper/gh-cred-helper.sh
common --credential_helper=codeload.github.com=%workspace%/tools/credhelper/gh-cred-helper.sh
```

### Option B: ~/.netrc

```
machine api.github.com
  login <your-github-username>
  password <gh-personal-access-token-with-repo-scope>

machine codeload.github.com
  login <your-github-username>
  password <gh-personal-access-token-with-repo-scope>

machine raw.githubusercontent.com
  login <your-github-username>
  password <gh-personal-access-token-with-repo-scope>
```

Run chmod 600 ~/.netrc. Bazel reads this automatically.

## Maintenance

Adding a new version or onboarding a new module goes through rels:
https://github.com/tomato-bazel/bazel-registry/tree/main/tools/rels

```sh
# After the wrapper's native CI passes, publish its immutable version tag.
# In the registry checkout, register that public tag through the standard tool:
bazel run //tools/rels:rels -- release \
  --repo tomato-bazel/rules_lang --version 0.5.1 --registry-root "$PWD"
bazel run //:readme.write
bazel test //... --test_output=errors

git add modules/rules_lang README.md
git commit -m "Register rules_lang 0.5.1"
# Open a pull request; merge after required checks pass.
```

Public wrapper registration needs no private source token. Keep the engine source
private, publish compiled Atlas assets separately, and verify the hosted registry
with an anonymous consumer after the registry change is live.

## When to use this registry

Use this registry for tomato-bazel public modules and Fastverk modules.

## Patched versions of upstream modules

A version with `.tbzl.N` at the end is an upstream release with the patches in
`modules/<name>/<version>/patches` on top. `source.json` names the upstream
archive, and nothing is copied. Bazel sorts `0.76.2.tbzl.1` after `0.76.2` and
before `0.76.3`.

| Module | Patch | What it does |
|---|---|---|
| `rules_rust` 0.76.2.tbzl.1 | `one_rustc.patch` | With pipelined compilation, an executor that knows `early-output-of` can take a crate's metadata from the full compile while it runs, and leave out the second `rustc`. Bazel ignores it and builds as with 0.76.2. |

## Module-table maintenance

Regenerate README from local metadata with:

```sh
bazel run //:readme.write
```

The companion test target //:readme.write_test detects drift in CI.
