# Hello TestFlight

A tiny SwiftUI app that tests the "every PR becomes a TestFlight build" setup.
No Mac needed: GitHub Actions builds the app on a cloud Mac, signs it and uploads it
to TestFlight. Then it comments on the PR when the build is ready on your phone.

## How it works

1. A PR is opened or updated, which starts `.github/workflows/testflight.yml`.
2. A macOS runner generates the Xcode project from `project.yml` with XcodeGen, then
   archives, signs and uploads the build. The build number goes up automatically.
3. A Linux job waits for Apple to process the build. It sets TestFlight's **What to Test**
   note to `PR #N – title` and comments on the PR.
4. You install the build from the TestFlight app. The app's home screen shows which PR
   it came from.

Merges to `main` build the same way and are labeled `main @ <commit>`.

## One-time setup (all doable on an iPhone)

Some Apple pages work better if you tap **aA → Request Desktop Website** in Safari.

### Apple

1. **Join the Apple Developer Program.** Use the *Apple Developer* app: Account → Enroll.
   It costs $99/year, and approval can take up to 48 hours.
2. **Find your Team ID.** Go to developer.apple.com/account → *Membership details* →
   **Team ID**. It is 10 characters, like `AB12CD34EF`.
3. **Register a bundle ID.** Go to developer.apple.com/account/resources/identifiers →
   **+** → *App IDs* → *App*. Pick *Explicit* and enter something unique, like
   `com.yourname.hellotf`. You don't need any capabilities.
4. **Create the app.** Go to appstoreconnect.apple.com → *Apps* → **+** → *New App*.
   Choose iOS, any name that isn't already taken on the App Store, the bundle ID from
   step 3, any SKU, and Full Access.
5. **Create an API key.** In App Store Connect, go to *Users and Access* → *Integrations*
   → *App Store Connect API* → *Team Keys*. Tap *Request Access* first if Apple asks.
   Generate a key named `GitHub CI` with **Admin** access. Admin is needed so the build
   can create signing certificates. Then:
   - Write down the **Issuer ID** (above the table) and the **Key ID**.
   - **Download the .p8 file.** Apple only lets you download it once.
6. **Set up TestFlight testers.** Open the app in App Store Connect → *TestFlight* →
   *Internal Testing* → **+**. Name the group, turn on **automatic distribution**, and
   add yourself. Install the **TestFlight** app from the App Store.

### GitHub

Go to the repo → *Settings* → *Secrets and variables* → *Actions*.

Under **Secrets**, add:

| Name | Value |
| --- | --- |
| `ASC_KEY_ID` | The Key ID from step 5 |
| `ASC_ISSUER_ID` | The Issuer ID from step 5 |
| `ASC_KEY_P8` | The whole text of the .p8 file, including the `-----BEGIN…` and `-----END…` lines |
| `APPLE_TEAM_ID` | The Team ID from step 2 |

Under **Variables**, add:

| Name | Value |
| --- | --- |
| `BUNDLE_ID` | The bundle ID from step 3 |

**To copy the .p8 text on iPhone:** open the Files app → *Downloads*. Long-press
`AuthKey_XXXX.p8` → *Rename* → change the ending to `.txt`. Open the file, select all
the text, and copy it.

Once everything is set, open the PR's *Checks* tab and re-run the failed job. You can
also just push a new commit.

## Cost

Public repos get free macOS minutes. A private repo on the free plan gets about
200 macOS minutes a month, which is roughly 20–40 builds. The waiting step runs on
Linux, which uses far fewer minutes.
