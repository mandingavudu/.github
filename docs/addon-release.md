# Shared addon releases

The **Addon release** workflow in [mandingavudu/.github](https://github.com/mandingavudu/.github/actions/workflows/addon-release.yml) prepares changelogs, signs release tags, and publishes addons to CurseForge. Add a repository to the release GitHub App's installation to enroll it.

## Set up the release GitHub App

The GitHub App gives the workflow a bot identity for opening changelog PRs, pushing signed tags, and creating GitHub Releases.

1. Open **Settings → Developer settings → GitHub Apps → New GitHub App** for the account that owns the addon repositories. Pick a name and use the owner's GitHub profile URL as the homepage.
2. Turn off **Webhook → Active**. Under **Repository permissions**, set **Contents** and **Pull requests** to **Read and write**. Choose **Only on this account**, then create the app. [GitHub App registration](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/registering-a-github-app)
3. On the app's **General** page, copy the **Client ID**. Under **Private keys**, select **Generate a private key** to download the app's `.pem` file. [GitHub App private keys](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/managing-private-keys-for-github-apps#generating-private-keys)
4. Open **Install App**, select the repository owner, then choose **Only select repositories** and select the addons to manage. [GitHub App installation](https://docs.github.com/en/apps/using-github-apps/installing-your-own-github-app)

## Configure the shared repository

Add these values once in this repository under **Settings → Secrets and variables → Actions**.

| Name | Type | Value |
| --- | --- | --- |
| `RELEASE_APP_CLIENT_ID` | Variable | GitHub App client ID |
| `RELEASE_SIGNING_EMAIL` | Variable | Email of the GitHub account that owns the SSH signing key |
| `RELEASE_APP_PRIVATE_KEY` | Secret | Full contents of the GitHub App's downloaded `.pem` file |
| `RELEASE_SIGNING_KEY` | Secret | SSH private signing key with the public key registered on GitHub as a signing key |
| `CF_API_TOKEN` | Secret | CurseForge token with permission to publish the enrolled projects |

The app key authenticates the workflow to GitHub. The SSH key signs the Git tag. [GitHub tag signing](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-tags)

## Configure an addon repository

An enrolled addon needs a root TOC with `X-Curse-Project-ID`, a `README.md`, and a `CHANGELOG.md`. Use a stable `vX.Y.Z` tag on the first-parent history of the default branch with a matching first release heading, formatted as `# X.Y.Z` or `## X.Y.Z`.

For an addon that needs LibEQOL, add `.github/addon-release.json` to that addon repository. The workflow reads the file from the tagged commit and installs LibEQOL before packaging.

```json
{
  "install-libeqol": true
}
```

## Prepare and publish a release

The workflow checks for changes on Mondays at 19:00 Brasília time (BRT). A breaking Conventional Commit triggers a major bump, `feat` triggers a minor bump, and `fix` or `perf` triggers a patch bump. The workflow opens or updates one changelog-only PR when a release is due.

Squash-merge the changelog PR when ready. Every 30 minutes the workflow checks for merged release PRs and new manual tags. It signs an empty-message tag on the merged changelog commit, packages the addon, uploads it to CurseForge, and creates its GitHub Release. It then updates the CurseForge description from the tagged `README.md`.

## Run the workflow manually

Choose **Run workflow** on the **Addon release** workflow in this repository.

| Mode | What it does |
| --- | --- |
| `prepare` | Check for a version bump and open or update a changelog PR. Leave the repository blank to check all enrolled addons. |
| `scan` | Check for merged changelog PRs or eligible tags and publish pending releases. Leave the repository blank to scan all enrolled addons. |
| `publish` | Publish a specific existing `vX.Y.Z` tag. Enter the repository name and tag. |
| `description` | Sync the CurseForge description from the addon's default-branch README. Enter the repository name. |

## Release from a manual tag

Squash-merge the changelog with a heading for the release version. From that commit, create and push a signed tag with an empty message.

```bash
git tag -s -m '' v1.4.1
git push origin refs/tags/v1.4.1
```

The scan picks up stable tags on the first-parent history of the default branch when their version is newer than the latest published GitHub Release. For an addon with no GitHub Release yet, run `publish` with the tag to establish that starting point. Tags with an existing GitHub Release are skipped. A manual tag publication also updates the CurseForge project description from the tagged README.

The workflow records upload attempts in the shared repository's GitHub Deployments. If an attempt failed before the GitHub Release was created, check whether CurseForge received the upload. Use `publish` with `retry-upload` to try again once you have verified the file is absent.
