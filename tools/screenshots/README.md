# Screenshot tools (used for docs/screenshots)

- `shot_code.ps1 -File <path> -Line <n> -Out <png>`: opens the file in VS Code at line n (with `code -g`, no keystrokes) and
  captures the VS Code window (`capture_window.ps1`).
- `retake_code.ps1 [names…]`: the code screenshots retaken on 22 Nov 2026, with their line ranges (35 lines per picture).
- `term_shot.ps1`: runs a command in a PowerShell window and captures it.
- `emu.sh`: bash helpers for the Android emulator (`login`, `logout`, `tapc`, `shot`); the demo password is read from
  `backend/scripts/seed-demo-caregivers.js`.

VS Code for screenshots: open `.vscode-shots/ELDERA.code-workspace` (not in Git; it hides the side panel and sticky
scroll) with `code -r`, and turn on "Do Not Disturb" in the notification bell so pop-ups do not cover the code.
