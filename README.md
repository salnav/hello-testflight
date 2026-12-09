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

## One-time setup (on an iPhone, about 5 minutes)

You need an Apple Developer Program membership. Use Safari; if a page looks cramped,
tap **aA → Request Desktop Website**.

1. **Create an API key.** Go to appstoreconnect.apple.com → *Users and Access* →
   *Integrations* → *App Store Connect API* → *Team Keys* → **+**. Name it `GitHub CI`,
   give it **Admin** access, and generate it.
   - Note the **Key ID** and the **Issuer ID**.
   - **Download** the .p8 file. Apple only lets you download it once.
2. **Add the key to GitHub.** In the Files app, rename `AuthKey_XXXX.p8` to `.txt`, open
   it, and copy all the text. Then go to github.com → this repo → *Settings* →
   *Secrets and variables* → *Actions* → **New repository secret**:
   - **Name:** `ASC_KEY_P8`
   - **Value:** the copied text, including the BEGIN and END lines

   Then delete the file from your phone.
3. **Add the Key ID and Issuer ID.** These are identifiers, not secrets. Add them on the
   same page's **Variables** tab as `ASC_KEY_ID` and `ASC_ISSUER_ID`. (This repo already has them in the workflow file.) You can also send them
   to Claude to add.
4. **Run a build once.** It registers the app ID `com.salnav.hellotf` for you, then
   stops and asks for step 5.
5. **Create the app record.** Apple's API can't do this part. In App Store Connect, go to
   *Apps* → **+** → *New App*. Choose iOS, any name that isn't already taken, bundle ID
   `com.salnav.hellotf`, and any SKU. Then re-run the build.
6. Install the **TestFlight** app.

The workflow handles everything else: your Team ID, the TestFlight tester group with you
in it, signing, build numbers and labels.

To use a different bundle ID, set a `BUNDLE_ID` repository variable.

## Cost

Public repos get free macOS minutes. A private repo on the free plan gets about
200 macOS minutes a month, which is roughly 20–40 builds. The waiting step runs on
Linux, which uses far fewer minutes.
