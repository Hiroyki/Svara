# Changelog

## [2.1.0](https://github.com/Hiroyki/Svara/releases/tag/v2.1.0) · 2026-12-09

### Added
- Android app (Android 7.0+, arm64): the same interface in a WebView with the Python server running inside the app (Chaquopy). Background playback with a media notification and lock-screen, headset and Bluetooth controls; offline songs saved to Music/Svara; story cards through the Android share sheet.
- Linux packages for x86_64 and arm64: `.deb` and a portable `.tar.gz` with a no-sudo installer. Python, yt-dlp, Deno and ffmpeg are bundled; Svara opens in a WebKitGTK window, a Chromium app window, or your browser.
- `build-android.sh` and `build-linux.py`.
- Lite mode: turns off blur, backdrop filters, endless background animations and the spectrum analyser. On by default in the Android app and on devices with ≤4 GB RAM or ≤4 CPU cores; toggle it in the Sound panel.
- Android: seek bar in the media notification and on the lock screen; playback pauses when headphones are unplugged or Bluetooth disconnects.
- Library backup: playlists, likes, saved albums, podcast subscriptions and play counts are copied to a file in the app's data folder (`library.json`, with the previous copy in `library.prev.json`) on every change. If an update, a reinstall or a cleared WebView leaves the library empty, Svara restores it on launch. Windows: `%LOCALAPPDATA%\Senandung`, macOS: `~/Library/Application Support/Svara`, Linux: `~/.local/share/svara`, Android: the app's files folder.
- Export and import the library as a JSON file (**Cadangkan** and **Impor** on the Koleksi page). Importing merges: existing playlists stay, new ones are added.
- Desktop: left and right arrows on horizontal rows (playlists, albums, artists, moods, chips) when there is more to see, with a fade at the edge. Rows can also be dragged with the mouse.

### Changed
- `server.py` can run yt-dlp in-process (`PUTAR_INPROC=1`) and save offline songs without ffmpeg, writing tags and cover art with mutagen.
- The Linux cache lives in `~/.cache/svara`.
- Lighter server: 3 yt-dlp workers instead of 5 (2 on Android, one warmed a few seconds after startup), a search fully downloads only the top result (none on Android), a smaller in-memory song-start cache, and the old-cache duration fix runs once instead of on every launch. The Android audio cache is capped at 300 MB (`PUTAR_CACHE_MB`).
- yt-dlp no longer asks the `web` client, which needs a PO token and only slowed every song down; `visionos` goes first, then `tv_samsung`/`tv`/`ios_producer` (`ios_producer`/`android_vr` on Android), then yt-dlp's defaults on youtube.com.
- The browser is asked to keep Svara's storage persistent, so it is not cleared to free space.
- The Android APK is arm64-only and shrunk with R8 (~20 MB instead of ~29 MB); the unused `yt-dlp-ejs` and `websockets` are no longer bundled. Pass `-Psvara.abis=arm64-v8a,x86_64` for an emulator build.

### Fixed
- Some songs would not play ("… gagal diputar"):
  - When the `visionos` client refused a song, there was no other client to try; Svara now falls back to other clients and to the youtube.com URL.
  - yt-dlp could pick an HLS (m3u8) format that the player cannot read; only direct HTTPS audio is picked now.
  - A song whose link was refreshed while it started playing could be stitched from two different files (the in-memory start of one and the rest of another), and the same could happen to a song saved to the cache. Both are checked now, and a broken cached file is no longer kept.
  - A line printed by yt-dlp on stdout broke the worker's reply, so the song failed.
  - With yt-dlp installed by `pip install --user`, the worker could not import it (`-I` hides user packages) and every song failed with "worker yt-dlp mati". Svara now checks this and falls back to the one-process-per-song mode if the worker dies.
  - A song that fails is retried once with a fresh link and its cache cleared, instead of being skipped right away.
- Desktop: horizontal rows had no scrollbar and the mouse wheel only scrolls up and down, so playlists and albums past the edge could not be reached.
- Rows of cards started 12 px scrolled in, cutting off the first card's edge.
- Android: the back button closes dialogs, menus and the full-screen player first, and works on Android 16 (apps targeting API 36 no longer receive `onBackPressed`).
- Android: back no longer returns to the "Lagi nyiapin Svara…" loading screen.
- Android: cover art shows in the notification and on the lock screen (relative image URLs were ignored) and is downscaled to save memory.
- Android: the notification is rebuilt only when the song, cover or play state changes.
- Android: a crashed WebView renderer reloads the app instead of force-closing it.

## [2.0.0](https://github.com/Hiroyki/Svara/releases/tag/v2.0.0) · 2026-11-22

A complete rewrite: a lighter, faster desktop player with native apps for Windows and macOS.

### Added
- All-in-one installers: a Windows setup wizard (no admin needed) and a universal macOS DMG (Apple Silicon & Intel). Python, yt-dlp, Deno and ffmpeg are bundled.
- Adaptive home: daily mix, continue listening, mood cards and recommendations for your country.
- Endless Up Next radio mixes with mood chips, smart shuffle and saving the queue as a playlist.
- Gapless crossfade, a 5-band equalizer with presets and a spectrum visualizer.
- Karaoke lyrics, synced line by line, in a side panel or full screen.
- Svara Recap: minutes listened, top songs and artists, streaks.
- Story cards (1080×1920) for the current song or your Recap, with the native share sheet on macOS.
- Offline songs, podcasts, a floating mini player, a sleep timer, and light and dark themes.

### Changed
- New interface and new codebase: a vanilla JS interface on a local Python server, wrapped in Swift (macOS) and Go + WebView2 (Windows) apps.

## [1.0.0](https://github.com/Hiroyki/Svara/releases/tag/v1.0.0) · 2026-11-18

- First release (Next.js, Electron and Android).
