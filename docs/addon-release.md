# Shared addon releases

Each addon opts in by adding its own `.github/workflows/release.yml`. The caller defines the triggers and passes the credentials. The reusable workflow in `mandingavudu/.github` handles changelog PRs, signed tags, GitHub Releases, and CurseForge publishing.

## Set up an addon repository

1. Check that the default branch has a root TOC with a numeric `X-Curse-Project-ID`, a `README.md`, and a `CHANGELOG.md`. To prepare releases, the latest stable `vX.Y.Z` tag on the default branch's first-parent history must match the first release heading, formatted as `# X.Y.Z` or `## X.Y.Z`.
2. Enable squash merging under **Settings → General → Pull Requests**. In **Settings → Actions → General → Workflow permissions**, enable **Allow GitHub Actions to create and approve pull requests** so the workflow can open the changelog PR. If branch or tag rules apply, make sure GitHub Actions can update `automation/weekly-release` and create stable version tags. [GitHub Actions repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository#preventing-github-actions-from-creating-or-approving-pull-requests)
3. Register the SSH public key with the account that will sign releases, using **Settings → SSH and GPG keys → New SSH key → Signing Key**. Use an email associated with that account. [GitHub SSH signing keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account)
4. Add the following under **Settings → Secrets and variables → Actions** in the addon repo. The workflow uses GitHub's built-in token for GitHub writes.

   | Name | Type | Value |
   | --- | --- | --- |
   | `RELEASE_SIGNING_EMAIL` | Variable | Email of the GitHub account that owns the SSH signing key |
   | `RELEASE_SIGNING_KEY` | Secret | Full contents of the SSH private signing key |
   | `CF_API_TOKEN` | Secret | CurseForge upload token for the addon |

## Add the caller workflow

Add the following as `.github/workflows/release.yml` on the addon's default branch. The example prepares releases on Mondays at 19:00 BRT. Use the addon's default branch in the pull request trigger.

```yaml
name: Release

on:
  schedule:
    - cron: '0 19 * * 1'
      timezone: America/Sao_Paulo
  workflow_dispatch:
    inputs:
      mode:
        description: Release operation
        type: choice
        options: [run, prepare, scan, publish, description]
        default: run
      tag:
        description: Existing vX.Y.Z tag (required for publish)
        type: string
      retry-upload:
        description: Retry a prior attempt after checking CurseForge
        type: boolean
        default: false
  pull_request:
    branches: [main]
    types: [closed]
  push:
    tags: ['v[0-9]+.[0-9]+.[0-9]+']

jobs:
  release:
    uses: mandingavudu/.github/.github/workflows/addon-release.yml@main
    permissions:
      contents: write
      deployments: write
      pull-requests: write
    with:
      mode: ${{ inputs.mode || 'run' }}
      tag: ${{ inputs.tag }}
      retry-upload: ${{ inputs.retry-upload == true }}
      signing-email: ${{ vars.RELEASE_SIGNING_EMAIL }}
    secrets:
      signing-key: ${{ secrets.RELEASE_SIGNING_KEY }}
      curseforge-token: ${{ secrets.CF_API_TOKEN }}
```

If the addon needs LibEQOL, add `.github/addon-release.json` with the following setting. The publisher reads it from the tagged commit.

```json
{
  "install-libeqol": true
}
```

## Prepare and publish a release

A breaking Conventional Commit triggers a major bump, `feat` triggers a minor bump, and `fix` or `perf` triggers a patch bump. When a release is due, the scheduled run opens or updates a changelog-only PR. If GitHub shows **Approve workflows to run** on the PR, use it to start the checks. [GitHub token trigger behavior](https://docs.github.com/en/actions/concepts/security/github_token#when-github_token-triggers-workflow-runs)

Squash-merge the changelog PR. That starts a run in the addon repo which signs an empty-message tag on the squash commit, publishes it to GitHub and CurseForge, and updates the CurseForge description from the tagged README.

From the addon checkout, run the following to check for a pending release immediately. If there is a merged changelog PR or eligible unpublished tag, the workflow publishes it. If there is nothing ready to publish, it checks for a version bump and prepares a changelog PR when needed.

```bash
gh workflow run release.yml -f mode=run
```

| Manual mode | What it does |
| --- | --- |
| `run` | Publish a pending release or prepare the next changelog PR. |
| `prepare` | Check for a version bump and open or update the changelog PR. |
| `scan` | Publish a pending release after a changelog merge or tag push. |
| `publish` | Publish a specific existing `vX.Y.Z` tag. Fill in the tag input. |
| `description` | Sync the CurseForge description from the addon's default-branch README. |

## Release from a manual tag

Squash-merge the changelog with the new version heading. From the release commit, create and push a signed tag with an empty message.

```bash
git tag -s -m '' v1.4.1
git push origin refs/tags/v1.4.1
```

A manually pushed stable tag starts publication. Use `gh workflow run release.yml -f mode=publish -f tag=v1.4.1` to publish an existing tag directly. Tags with existing GitHub Releases are skipped.

The workflow records upload attempts in the addon repo's GitHub Deployments. If a run fails before the GitHub Release is created, check CurseForge for the file. If the file is absent, rerun `publish` with `retry-upload` enabled.
