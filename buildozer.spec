[app]
title = Mera Kivy Game
package.name = merakivygame
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1
requirements = python3,kivy
fullscreen = 1
orientation = portrait
android.archs = arm64-v8a
android.allow_backup = True
android.api = 34
android.minapi = 21
android.ndk = 25b
android.build_tools_version = 33.0.2
android.accept_sdk_license=True

[buildozer]
log_level = 2
warn_on_root = 1
