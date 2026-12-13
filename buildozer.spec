[app]
title = Crypt Rush
package.name = cryptrush
package.domain = com.cryptrush.game
source.dir = .
source.include_exts = py,png,jpg,jpeg
source.exclude_dirs = .git,.buildozer,bin,__pycache__
version = 0.1.10
requirements = python3,pygame
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/android/icon.png
android.api = 36
android.build_tools_version = 36.1.0
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = False
p4a.bootstrap = sdl2
# Start and remain in landscape (either landscape rotation is supported).
android.manifest.orientation = sensorLandscape

[buildozer]
log_level = 2
warn_on_root = 1

