# Troubleshooting

| Symptom | Check |
| --- | --- |
| Missing Qt | Run doctor. Install PySide6 QtWidgets for the same Python that launches the bridge. Verify `python3 -c 'import PySide6.QtWidgets'`. |
| No chooser | Check the active desktop portal and user bus. Connect may activate an idle portal. On Plasma use xdg-desktop-portal-kde. |
| Selection cancelled | Click Reconnect when ready. A denial ends the request immediately. |
| Capture only | Your portal may grant screen sharing independently. A wlr backend may offer only ScreenCast. Try a full desktop backend supported by your compositor. |
| No lock state | Start the desktop's normal lock service. This build checks the freedesktop and GNOME screen saver interfaces. |
| No fresh frame | Check `systemctl --user status pipewire wireplumber xdg-desktop-portal` locally. Choose one complete monitor and try visible motion. |
| Unknown geometry | Stop, check the display layout and choose one monitor again. Missing position or size disables pointer control. |
| Scope or cursor rejected | Choose a full monitor with embedded cursor support. Avoid a specific NOCA window or root request. |
| Private test failed | Check Xvfb, Xlib, PySide6, Pillow XCB support and the pinned Python controller. Run from the activated test environment. |
| NOCA not ready | Verify the unmodified X11 path first. Portal capture lacks full preflight and cursor facts. Check the separate provisioning guide. |
| Flatpak backend differs | Run the native app in the user's graphical session. A nested desktop may have its own bus and permissions. |

On KDE, the session chooser may combine input and screen sharing into one
dialog. A read-only property probe cannot establish which devices the user
will approve. For redacted support data choose **Copy Diagnostics**. Only
share the generated report after reviewing it.
