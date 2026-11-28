# Shared GitHub configuration

Shared repository settings and addon release automation for `mandingavudu`.

## Workflows

### addon-release

Manages releases for the addons enrolled in the GitHub App. It prepares changelog pull requests, signs release tags after merge, and publishes tagged addons to CurseForge. [Workflow file](.github/workflows/addon-release.yml) · [Setup and release guide](docs/addon-release.md)

## Actions

### discover-addon-repositories

Lists active addon repositories in the release App installation and resolves optional packaging settings. [Action file](.github/actions/discover-addon-repositories/action.yml)

### prepare-release

Calculates the next version from Conventional Commits and adds a changelog entry when a release is due. [Action file](.github/actions/prepare-release/action.yml)

### plan-addon-release

Finds an eligible manual tag or a merged changelog pull request ready for signing. [Action file](.github/actions/plan-addon-release/action.yml)

### sign-release-tag

Validates the merged changelog commit, then signs and pushes its release tag. [Action file](.github/actions/sign-release-tag/action.yml)

### publish-addon

Packages and uploads tagged addons and syncs the CurseForge project description from the addon's README. [Action file](.github/actions/publish-addon/action.yml)
