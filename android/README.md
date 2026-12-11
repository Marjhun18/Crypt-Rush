# Android packaging

Buildozer packages this Pygame game through python-for-android. Build under a
Linux/WSL path with **no spaces** (python-for-android rejects spaces in its
storage path). Example after copying the project into `~/cryptrush`:

```bash
cd ~/cryptrush
buildozer android debug
```

The debug APK is written under `bin/`. Copy the APK from `bin/` to a Windows-accessible folder if needed. Install it on real phones and verify touch movement, menus, save persistence, audio, pause/resume and aspect fit before calling it release-ready. The 320x180 virtual canvas is scaled proportionally; non-16:9 landscape screens should show letterboxing, not stretch/crop.

This is a debug build configuration, not a Play release. Pygame Android packaging depends on third-party Python-for-Android recipes, and device testing is still required. Do not commit signing keys or passwords.


