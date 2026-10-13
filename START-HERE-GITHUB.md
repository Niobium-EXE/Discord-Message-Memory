# Discord Message Memory — v1.5.7 GitHub and Chrome Web Store setup

This update adds a **Chrome Web Store API v2** publishing job. When you create a GitHub Release, GitHub Actions will:

1. Continue building the signed CRX and the ZIP for GitHub Releases.
2. Continue updating GitHub Pages `update.xml` (for browsers allowing self-hosted CRX updates).
3. **If configured**, build a clean ZIP and automatically upload and submit it to your **existing Chrome Web Store item**.
4. Google will review the update; if approved, it automatically becomes available to users through their browsers, with the same Chrome Web Store extension ID.

The in-extension *Check for updates* and *Apply packed update* controls have been removed. The GitHub CRX remains optional for browsers that allow it; **Chrome Web Store installs update through Chrome Web Store, not GitHub Pages**.

**Important safety:** Do not uninstall your current extension just to update it. An extension ID change means a separate storage area. Export any important chats before changing installation methods. The existing repo manifest's `key` and `update_url` are **preserved for the packed GitHub release**; they're deliberately excluded from the separate Chrome Web Store upload ZIP. The extension's database and other saved settings are not reset.

## Part A — One-time Google Cloud setup

You need a Google Cloud project and a service account. You **do not** need to enter any password or API key into the extension itself.

1. Open [Google Cloud Console](https://console.cloud.google.com/) and sign in to a Google Account you control.
2. At the top, select/create a Google Cloud **project** (e.g. `Discord Message Memory Publishing`).
3. Go to **APIs & Services → Library**, search for **Chrome Web Store API**, and press **Enable**.
4. Go to **IAM & Admin → Service Accounts → Create service account**. Name it something like `discord-message-memory-publisher`. You don't need to assign it a project IAM role just to publish to the Web Store. Create it.
5. Copy the service account email address (ends in `iam.gserviceaccount.com`).
6. Open the [Chrome Web Store Developer Dashboard](https://chrome.google.com/webstore/devconsole), go to **Account**, and find **Service account**. Add the email address you copied. This authorizes it to publish for your Chrome Web Store publisher. (At present Google allows one service account per publisher.)
7. Go back to Google Cloud, click the service account, open **Keys → Add key → Create new key → JSON**. Save the downloaded `.json` somewhere private. **Do not add it to your GitHub repository, commit it, email it, or share it in screenshots.** If your Google Cloud organization prevents creating JSON keys, use the OAuth alternative described in Google's documentation; the included workflow currently expects a service-account JSON secret.

Official instructions: [Use a service account with the Chrome Web Store API](https://developer.chrome.com/docs/webstore/service-accounts).

## Part B — One-time GitHub configuration

Go to your repo: <https://github.com/Niobium-EXE/Discord-Message-Memory>

**1. Add the service-account credential as a GitHub Secret.**

- In the repository: **Settings → Secrets and variables → Actions → Secrets → New repository secret**.
- Name: `CWS_SERVICE_ACCOUNT_JSON`.
- Value: Open the JSON file you downloaded using Notepad. Copy and paste **its entire JSON contents** into the secret's Value box. Click **Add secret**.
- This is sensitive. Keep it only in GitHub Secrets and your private secure backup.

**2. Set these two GitHub Actions Variables** (not Secrets):

Go to **Settings → Secrets and variables → Actions → Variables → New repository variable**.

| Variable | Value |
| --- | --- |
| `CWS_PUBLISHER_ID` | Your publisher ID from the Chrome Web Store Dashboard, **Publisher / Settings**. |
| `CWS_EXTENSION_ID` | The **extension ID of your existing Chrome Web Store listing** (32 lower-case letters), not the ID of your GitHub CRX or old unpacked extension. |

Make sure these names are exact. Variables are not credentials; these identifiers are public. The GitHub workflow **skips the Web Store job** until both variables are defined. If the two variables exist but the JSON secret is missing/invalid, the job fails with a clear error rather than claiming publication worked.

**3. Keep your original GitHub CRX signing secret** `CRX_PRIVATE_KEY_B64` exactly as it is. Never change/recreate it or your GitHub-packed extension ID may change.

**4. Make sure your existing Web Store listing has been initially published** and its **Store listing** and **Privacy** requirements are complete. The API updates an existing item; it cannot create the first listing. The Web Store API publishes with the item's current visibility (e.g. Unlisted/Public). If you've changed visibility in the Dashboard, Google says you must manually publish once with the new visibility before API publication works.

## Part C — Publish v1.5.7 and later

1. Extract **Discord-Message-Memory-v1.5.7-GitHub-ready.zip**.
2. Copy the files *inside* its `discord_message_memory_v1.5.7_repo_ready` folder into the root of your cloned GitHub repository. `.github/workflows/publish-crx.yml` must end up in **`<repo>/.github/workflows/publish-crx.yml`**, not inside an extra subfolder.
3. In GitHub Desktop, **Commit to main** and **Push origin**.
4. On GitHub **Releases → Draft a new release**, select/create tag **`v1.5.7`**, target **`main`**, give it a title, **leave Assets empty**, and click **Publish release**.
5. Open the repo **Actions** tab. The job `packed-release` builds the GitHub assets and deploys Pages. After that succeeds, `chrome-web-store` builds the store ZIP and submits it automatically (if configured).
6. Open your Chrome Web Store Developer Dashboard to view Google's review/approval status. Approval is **not immediate or guaranteed**, and Google may request changes. You only need to repeat the GitHub release steps for future code updates; the API credentials stay saved.

Future versions: increase the `version` in `manifest.json` and create a matching GitHub release tag. If you're using the generated packages, this is already done for v1.5.7.

## Troubleshooting

- **Web Store job says Skipped:** Add GitHub variables `CWS_PUBLISHER_ID` and `CWS_EXTENSION_ID`. Re-run workflow or publish the next version after configuring them.
- **Permission denied / 403:** Confirm Chrome Web Store API is enabled in Google Cloud, the service account email is added to your *publisher* in the Developer Dashboard, and the item/publisher IDs are correct.
- **Missing service account JSON:** Check the GitHub secret name `CWS_SERVICE_ACCOUNT_JSON` and paste all of the JSON.
- **Upload rejected because version is already installed/submitted:** Use a *higher* `manifest.json` version, with the matching release tag. The API does not accept the same version twice.
- **Web Store changes remain under review:** That's normal. Google must approve most extension code changes before users receive the update.
- **GitHub release succeeded, Web Store job failed:** The signed CRX/ZIP already published to GitHub; inspect the failed `chrome-web-store` job logs and fix its configuration before trying again. Don't republish the *same* version if an earlier submission is currently under review.
- **Users report missing chats:** Make sure they updated the *same installed extension/store listing*. Replacing a different extension ID makes it look like chats disappeared because storage is scoped by extension ID. Back up/import histories if changing IDs; never promise cross-ID storage migration without a backup.

Google's current API documentation: <https://developer.chrome.com/docs/webstore/using-api>
