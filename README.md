# Hermes Desktop for Intel Macs (unofficial)

This repo follows [Hermes Agent](https://github.com/NousResearch/hermes-agent) by Nous Research and builds its desktop app for Intel Macs. The official Mac download is for Apple Silicon, so this is for those of us still using Intel Macs.

If you'd rather build it yourself, install the official [command line version](https://github.com/NousResearch/hermes-agent#readme) and run `hermes desktop`. It builds the desktop app on your Mac and opens it.

There are no new features here and the Hermes code isn't kept in this repo. Each build downloads the code for a released version from Nous Research and runs their own build script.

This is not an official version.

## Installing

You need an Intel Mac with macOS 13 or later. If you have an Apple Silicon Mac, use the official download.

1. Go to the [latest release](https://github.com/hrishim/hermes-intel-mac/releases/latest). Under Assets, download the file ending in `intel-mac-unofficial.zip` and unzip it. It is about 830 MB.
2. Move the app to Applications and open it. It is called Hermes Agent Intel and has a red icon with a short code on it. The code is the Hermes commit it was built from, not the release number. In v1.1.2 and v1.1.3 the code is in the app's name instead of "Intel".
3. macOS will block the app, because it isn't signed with a paid Apple developer account. Close the warning without moving the app to the Trash.
4. Open System Settings, click Privacy & Security and scroll down to the Security section near the bottom. Click **Open Anyway** next to the message about Hermes, and enter your Mac password if it asks.

If you don't see **Open Anyway**, open the app again, close the warning and go back to that page. The button only shows up after macOS has blocked the app, and it goes away after about an hour.

The first start can take several minutes, because Hermes has to set up its Python packages. The icon may bounce in the Dock for a while before a window opens. If the local agent is missing, wait a few minutes, then quit the app and open it again.

If macOS says the app is damaged, run this and open it again. Change the name to match the app you downloaded.

```
xattr -dr com.apple.quarantine "/Applications/Hermes Agent Intel.app"
```

You can compare the download with the `.sha256` file on the release page:

```
shasum -a 256 ~/Downloads/Hermes-Desktop-*-intel-mac-unofficial.zip
```

## Updates

The app doesn't update itself. To update, quit Hermes, delete the old app and move the new one to Applications.

A check runs here once a day, and when Hermes has a new stable release it gets built and added to [Releases](../../releases). If they put out more than one in a day, only the newest is built. To hear about new builds, click Watch at the top of this page, then Custom, then Releases.

## What is different

There are three small changes, all in [change_hermes.py](scripts/change_hermes.py).

- Bitwarden's `bws` tool is left out because its licence doesn't allow sharing copies. Hermes can download it from Bitwarden if you use that feature.
- Hermes marks builds that aren't official with a red icon and a number. Both are still on the icon, so you can tell this isn't the official app. The number is the Hermes commit it was built from. Hermes would also give each of these builds a new name and a new settings folder. Here the app is always called Hermes Agent Intel and uses `HermesBundledIntel`, so your desktop settings stay when you update. The terminal command is `hermes-intel`.
- The version number in the app is set to the Hermes release it was built from. Hermes doesn't always update that number in its code. The Intel build of v1.1.2 came out before this change, so it shows 1.0.6.

Every build runs on GitHub's machines and you can read the full log under [Actions](../../actions).

## Licences

Hermes Agent is under the MIT licence, copyright Nous Research. The app also contains other tools under their own licences. One of them is ffmpeg, which is under the GPL, and each release links to its source code. The build files in this repo are under the MIT licence.
