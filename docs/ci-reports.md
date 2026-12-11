# CI and GitHub Pages reports

## Checks

`ci.yml` automatically starts only for pushes to `main`, using a trigger-level
branch filter. Feature-branch pushes do not create skipped default-branch runs;
pull requests run `pull-request.yml`. Manual default-branch runs remain available.

`checks.yml` is shared by default-branch and pull-request workflows. It discovers
`services/*/pyproject.toml` and `libs/*/pyproject.toml` for a dynamic job matrix,
including an independent `monorepo` job even when there are no members.
`fail-fast: false` lets healthy members finish when another fails collection.
A separate tooling job checks the generated README, runs `just check-infra` and
builds documentation. Static security runs through the reusable `security.yml`. ZAP additionally runs
for API/auth, nginx/Compose and other security-relevant changes (see
[Security checks](security.md#static-analysis-and-dynamic-tests)).
The reporting job also waits for security and collects its artifacts, including
when scans fail. It publishes the native static-analysis and ZAP HTML reports
through the [security report index](security.md#static-analysis-and-dynamic-tests).
The final **Repository checks** job requires discovery, tooling, all selected
members, applicable security checks and report generation to succeed. Failed, skipped or
cancelled dependencies fail this gate. Publication is independent of this gate.

Pants owns the dependency graph and CI target selection. Each member scaffold
includes a `BUILD` file covering its Python sources, tests, and other files.
Pants infers first-party dependencies from Python imports. uv continues to own
package installation and its lockfile; Just runs the existing lint/test commands.
For runtime relationships that cannot be inferred from imports, add an explicit
dependency such as `libs/common:member` to the consumer's `python_sources` target
in its `BUILD` file. Manifest declarations alone do not create Pants graph edges.

PR discovery runs `pants --changed-since=<merge-base> --changed-dependents=transitive list`
and converts its target addresses into unique member paths with `jq`. The `monorepo` scope
always runs. Member metadata/assets are dependencies of that member's Python
targets; shared configuration, lockfiles, and tooling are dependencies of all
members. Deletions and renames run the full matrix because a removed import may
no longer have an owner in the current graph. Default-branch publication also
checks every member, keeping published reports and Allure history complete.

Install the [Pants launcher](https://www.pantsbuild.org/stable/docs/getting-started/installing-pants)
for local queries; `pants.toml` pins the engine version. CI installs it in discovery.
There is no generated dependency graph or dependency regeneration command:

```bash
pants dependencies --transitive services/api:member
pants dependents --transitive libs/common::
pants --changed-since=HEAD --changed-dependents=transitive list
```

See [Pants target selection](https://www.pantsbuild.org/stable/docs/using-pants/advanced-target-selection)
for native filters and changed-file options. PRs build Allure reports for selected
scopes only; unselected members have unavailable results in the combined artifact.

The same Just commands run locally and in CI:

```bash
just check services/api
just test libs/common
just lint monorepo
just check
just reports
just check-infra
just security-static
```

Each member's pytest invocation runs from its directory, installs its declared
workspace/runtime dependencies and shared dev tools into `.venvs/<group>/<name>`,
and measures only its own `src/`. The shared uv lockfile still resolves the whole
workspace. Separate environments expose imports of unrelated workspace packages;
they do not prevent access to transitive or tooling dependencies.

The `monorepo` tests use a separate environment with all members installed. Their
coverage does not contribute to member badges. Empty `monorepo` suites are
allowed; empty member suites fail. Root scripts and workspace-level tests are linted
under the `monorepo` scope, along with the shared root `conftest.py`. Members
run their own lint and formatting checks.

Native Ruff, pytest, coverage, and Allure outputs go directly to each scope's
report directory. `build_reports.py` only summarizes those outputs; it neither
runs checks nor partitions workspace-wide results. Missing results/tool errors
show unavailable, empty suites show no tests, and skipped suites show skipped.
Reports are published after failing checks when report generation succeeds;
the checks keep their failure status. Same-repository PRs also publish a snapshot
of their reports, while fork runs retain artifacts only.

## Pull request summaries

Both CI workflows call `publish-reports.yml` after reports are retained, including
after failed tests. It uses
[JamesIves/github-pages-deploy-action](https://github.com/JamesIves/github-pages-deploy-action)
to update the `gh-pages` branch. `pages.yml` then uses GitHub's checkout,
upload-artifact, and deploy Pages actions to publish it. PR reports live under
`/pr-preview/pr-<number>/<scope>/allure/`.
Each PR update replaces that PR's preview; main-site updates preserve previews.

After updating the preview branch, the PR workflow dispatches `pages.yml` on the
default branch and waits for that specific deployment run to succeed. A newly
dispatched run may briefly return HTTP 404; the workflow retries that lookup up
to 12 times at five-second intervals before starting the deployment watcher.
Other lookup errors and failed deployments still fail publication. After a
successful deployment, the official
[allure-framework/allure-action](https://github.com/allure-framework/allure-action)
posts or updates the summary **with links** to the hosted PR reports. If deployment
fails, times out, or the Pages URL cannot be resolved, the summary job fails and
leaves the previous PR comment unchanged. It never replaces existing report
links with an empty column. The job summary points to the retained `check-reports`
artifact for the failed run; rerun the summary job to retry publication and update
the comment. If updating `gh-pages` fails, the publisher fails and the summary job
does not run. The URL comes from the
Pages API, or the optional repository variable `PAGES_BASE_URL` for an explicitly
configured public URL. A configured URL never bypasses the successful-deploy check.
Embedded report URLs are removed from the summary input so failed deployments
cannot fall back to an old link.
Runs for the same PR
are serialized so another run cannot replace its preview before the summary is
posted. The wait runs after the publisher releases the shared Pages concurrency
group, allowing the deployment to start. The action
reads only Allure report folders, excluding the custom `summary.json` files from
`just reports`. It is pinned to `v0.9.0`, whose native table has one row per report,
including empty matrix members. Dependabot excludes `0.10+` because those releases
switch to an aggregate table. The `summary` job only prepares the inputs and invokes this action once; it
does not post a second test summary. A separate sticky security comment contains
sections with each scanner/scan identity's status, findings by severity and direct
HTML links. It does not repeat Allure statistics.
Both sections share one HTML table so corresponding columns have identical widths
in GitHub comments. The reporting job prepares this comment from the native reports; the summary
job resolves its relative links against the successfully deployed Pages URL.
Both comments are updated only after successful Pages deployment.
`build_reports.py` produces Pages indexes and
badge data. Allure's renderer owns the test summary; the security tables use
`templates/reports/security-comment.md.jinja` and the existing sticky-comment action.
Rechecked on 2026-12-04: [v0.10.3](https://github.com/allure-framework/allure-action/blob/v0.10.3/src/index.ts)
still delegates to `renderReportSummaryMarkdown`; the
[shared renderer](https://github.com/allure-framework/allure3/blob/main/packages/ci/src/reportMarkdown.ts)
produces total/environment rows rather than a row for each ordinary report.
Keep the pin and Dependabot exclusion until an upstream option preserves all
scope rows, including empty scopes; review the pin and its dependencies periodically.

The report generator itself is pinned separately to **Allure 3.33.0**, with an npm
lockfile and `npm ci --prefix .github`. Use Node 24 (as CI does); Node 22.18+ and
26+ are also supported by its dependency tree. This upgrade fixes the old
DOMPurify dependency while preserving the native 0.9 PR table, single-file reports
and JSONL history. See the [upstream release notes](https://github.com/allure-framework/allure3/releases/tag/v3.33.0).
Compatibility was checked with real results, restored history, an empty scope and
a failed-test scope, including summaries without a hosted URL.

The 2026-12-04 npm audit still reports moderate advisories in transitive `glob`
and `minimatch`. Their fixes require versions outside the generator's declared
dependency ranges; no untested major overrides are installed. Track upstream
updates through Dependabot and rerun `npm audit --prefix .github`. This is a
remaining reporting-tool dependency limitation, separate from the application
source scans and the ZAP results.

## Retention

Actions artifacts are retained for 14 days. Each PR update replaces that PR's
preview tree. Closed previews remain on Pages; automated preview cleanup is outside
the current scope. Publication checks that a PR is still open before updating its
preview. Main-site updates preserve previews.

Each scope's Allure JSONL history retains at most 100 runs, including the current
run, and remains subject to GitHub cache eviction. It is restored
from the PR's base branch and saved only by the actual default branch.

## Required repository settings

After merging these workflows, configure branch protection/rulesets to require
the **Repository checks** job (select its emitted check name in GitHub). Do not
require the changing matrix names or the conditional ZAP job. Enable GitHub Actions
as the Pages source, keep the `github-pages` environment restricted to the default
branch, and allow Actions to write PR comments/checks and publish `gh-pages`.
The repository/organization policy must permit the scoped workflow permissions.
`pages.yml` must first exist on the default branch.

These are operator configuration steps, not settings applied by editing this
repository. Fork/Dependabot PRs intentionally retain artifacts without comments
or publication. No PAT is needed. If using a custom public URL, set
`PAGES_BASE_URL`; ordinary project/user Pages and configured custom domains use
the API value automatically. README badges remain explicitly bound below.

The workflows preserve `queue: max` to avoid discarding pending publications.
GitHub supports it since [May 2026](https://github.blog/changelog/2026-05-07-github-actions-concurrency-groups-now-allow-larger-queues/);
older actionlint versions need a narrow ignore for the unsupported `queue` key.

PR reports restore the latest available base-branch Allure history to identify
new tests. They never save PR history into the base-branch cache. Without any
baseline, Allure treats the run as the first run and marks its tests new.

Fork and Dependabot PRs retain artifacts but skip publishing because their
tokens are read-only. The publisher can update `gh-pages`; the summary job can
dispatch the deployment and write PR comments and checks. Test jobs remain
read-only. The first PR preview seeds `gh-pages` from a successful default-branch
run's documentation and report artifacts, preserving the existing website.
If those seed artifacts have expired after 14 days, rerun default-branch CI before
the first preview; the publisher fails instead of creating a preview-only root site.

Keep Pages configured with **GitHub Actions** as its source. `pages.yml` runs
on the default branch, preserving the existing main-only `github-pages`
environment policy. Default-branch CI triggers it through `workflow_run`, filtered
to runs on `main`; PRs
dispatch it explicitly before posting their summary, and manual runs remain
available. The workflow must exist on the default branch before either trigger
can be used. The downloadable `check-reports` artifact remains available as well.

## Browser failure videos

Monorepo, service, and library pytest configurations enable
`--video=retain-on-failure`. Tests using pytest-playwright's managed browser
fixtures record videos; passing-test recordings are discarded. Install the
browser before running UI tests, for example
`uv run --group dev python -m playwright install chromium`. Linux CI also needs
`playwright install --with-deps chromium` and the application under test running.
Tests that do not use a browser do not launch one.

Raw videos live under `reports/<scope>/playwright/<test>/`. The root `conftest.py`
attaches finalized WebM files to the corresponding failed Allure test, including
setup or teardown failures when a recording exists. Member pytest configurations
set `--confcutdir=../..` to load this shared hook while retaining their own test
and coverage settings. No per-test attachment code is needed.

Allure copies attachments into `reports/<scope>/allure-results/`; the existing
artifact and Allure report jobs retain them. `just test <scope>` clears that
scope's old videos and Allure results before running. Override recording when
needed with `PYTEST_ADDOPTS='--video=off' just test <scope>`. Contexts created
manually outside the pytest-playwright fixtures need their own recording setup.

This follows the [Allure pytest-playwright video guide](https://allurereport.org/docs/guides/pytest-playwright-video/),
with attachment after the teardown report so pytest-playwright has finished
retaining its artifacts. Attachment errors are logged without replacing the
test's original failure.

## Badge setup

GitHub Pages is configured with **GitHub Actions** as its source at
<https://alexxios.github.io/python-course-project/>. The README and scaffold
templates already use this URL for their badges and report links. The one-time
setup workflow and binding script were removed after configuration.

Default-branch CI builds the documentation and reports; the shared publisher
deploys them alongside PR snapshots. Badges become available after the first
successful deployment. No custom token or secret is required.

Future `just new-service` and `just new-lib` commands render direct links from
the bound templates without Git/network access or a saved URL configuration.
Running Cookiecutter directly on either member template works the same way.
The setup preserves member prose and updates only standalone Shields lint,
tests, and coverage badge lines. Normal codegen never rewrites member READMEs.

After a Pages/domain move, update the plain report URLs and URL-encoded Shields
endpoints in existing member READMEs, `templates/service/*/README.md`,
`templates/lib/*/README.md`, and `templates/readme/header.md.jinja`, then run
`just codegen`. Shields needs public access to the endpoint JSON.

## Published layout

```text
/
├── index.html                         MkDocs documentation
├── ci-reports/                        This guide
└── reports/
    ├── index.html                     Links and status for every scope
    ├── security/
    │   ├── index.html                 Scanner/pipeline statuses and report links
    │   ├── static.html                Bandit + Semgrep, rendered by SARIF Tools
    │   ├── {bandit,semgrep}.sarif      Native static-analysis results
    │   └── zap/                       Native HTML/Markdown scans and HTTP JUnit
    ├── services/<name>/
    │   ├── index.html                 Only this service's check results
    │   ├── badges/{lint,tests,coverage}.json
    │   ├── coverage/                  Only its source, from its tests
    │   ├── allure/                    Its Allure report and trends
    │   ├── allure-results/            Native results and attachments
    │   ├── playwright/                Retained browser failure videos
    │   ├── history.jsonl              Published Allure history snapshot
    │   ├── junit.xml
    │   ├── coverage.xml, coverage.json
    │   ├── ruff.json, ruff-format.json
    │   ├── lint.exit, format.exit, test.exit
    │   └── summary.json
    ├── libs/<name>/                   Same layout for each library
    └── monorepo/                      Separate workspace-level results
```

Pages deployment uses an Actions artifact built from the `gh-pages` branch.
The deployment action manages branch updates and preserves `/pr-preview/` when
replacing the default-branch site. Publishing jobs are serialized to avoid
overwriting concurrent updates. GitHub Pages keeps **GitHub Actions** as its
source; no separate branch-based Pages build is required.

Coverage pages exist only when data is available. Every badge opens its own
member's default-branch report, which links to its coverage and Allure pages.

## Allure history

The reporting job restores `.allure-history/` from a default-branch cache and
builds an Allure report for each scope using a separate `<scope>.jsonl` history
file. It then saves the histories using a unique run/attempt key. Failed test
runs still enter history. Default-branch workflows are serialized to avoid
competing history updates. Cache eviction starts new history.

PRs restore base-branch history and pass it to each scope's report generator,
without saving the resulting PR history cache. Each scope's artifact is uploaded
even if its checks fail; the reporting job collects them into `check-reports`
and, on the default branch, `default-site` for the shared publisher.
