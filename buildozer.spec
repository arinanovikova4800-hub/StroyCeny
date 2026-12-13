[app]
title = StroyCeny
package.name = stroyceny
package.domain = org.kgasu
source.dir = .
source.include_exts = py,kv,png,jpg,json,atlas,ttf,txt
source.exclude_dirs = docs,dist,tests,.git,.venv,__pycache__
version = 1.0
requirements = python3,kivy==2.3.1,kivymd==1.1.1,pillow
orientation = portrait
fullscreen = 0
android.archs = arm64-v8a
[buildozer]
log_level = 2
warn_on_root = 1
