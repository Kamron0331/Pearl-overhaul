# Pearl Reborn 0.3.0

Independent, open-source Windows macro and visual-detection starter. This is not a modified or authenticated copy of Pearl v1.4.2.

## Features
- Mouse click recording and JSON macro save/load
- Global F6 record toggle and F7 stop hotkeys
- Macro playback with finite or unlimited repeats and stop control
- Screenshot capture
- OpenCV template matching against a user-selected reference image
- Optional OCR through pytesseract + the separately installed Tesseract executable
- ZIP inventory and printable-string audit of a user-supplied original package
- Local-only authorization; no KeyAuth dependency or remote licensing calls

## Setup
Requires Windows 10/11 and Python 3.10+. Global hotkeys may require accessibility permissions or running in a normal interactive desktop session. Run `python -m venv .venv`, activate it, then `pip install -r requirements.txt` and `python main.py`.

## Build EXE
Run `build_windows.bat`. PyInstaller outputs `dist\PearlReborn\PearlReborn.exe` (one-folder build is more reliable for Qt). Test on a clean Windows machine before distribution.

## Visual matching
Choose a small, distinctive screenshot crop as the template. Matching is local and uses OpenCV normalized correlation. It reports a match and adds a click action at its center; it does not automatically execute that click. Review the coordinates before playback.

## Package audit
The Package audit tab reads filenames, sizes, and printable strings from a ZIP. It does not unpack-and-run files, decrypt vaults, alter compiled DLLs, forge authentication, or bypass paid services. A source-level replacement requires authorized source code from the maintainer.

## Safety
Use automation only in apps and games where it is permitted. Avoid unattended actions in financial, account-security, or destructive workflows. A stop control is provided.

MIT License.

## Developer checks
Run `python -m compileall -q .` and `python -m unittest discover -s tests -v` before packaging. The GUI and input hooks require an interactive Windows desktop; they cannot be meaningfully exercised in a headless Linux container.

## Current scope and limitations
This release is a functional starter codebase, not a binary-compatible Pearl clone. It intentionally does not forge KeyAuth responses, patch the original DLL, decrypt protected payloads, or bypass paid access. Exact feature parity requires authorized source or a working feature specification and the original package for read-only inspection.
