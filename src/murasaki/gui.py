"""Opt-in Windows desktop GUI automation with explicit local consent."""
from __future__ import annotations

import base64
import io
import os
import subprocess
import time
from pathlib import Path

from .workspace import Workspace


class GUIError(RuntimeError): pass

class DesktopGUI:
    def __init__(self, workspace: Workspace):
        self.workspace = workspace
        self.enabled = os.getenv("MURASAKI_GUI_ENABLED", "").lower() == "true"
        self.consent = os.getenv("MURASAKI_GUI_CONSENT", "") == "I_ALLOW_LOCAL_GUI_AUTOMATION"

    def _require(self):
        if not self.enabled or not self.consent:
            raise GUIError("Desktop GUI is disabled. Set MURASAKI_GUI_ENABLED=true and MURASAKI_GUI_CONSENT=I_ALLOW_LOCAL_GUI_AUTOMATION after reviewing the safety guide.")
        try:
            import pyautogui  # noqa: F401
        except ImportError as exc:
            raise GUIError("Optional dependency missing. Install with: pip install 'murasaki-coding-team[desktop]'") from exc

    def launch(self, executable: str, args: list[str] | None = None, wait_seconds: float = 2):
        self._require()
        if not executable or Path(executable).name in {"cmd.exe", "powershell.exe", "pwsh.exe", "bash", "sh"}:
            raise GUIError("Launch a specific application executable; shell launchers are not accepted.")
        proc = subprocess.Popen([executable, *(args or [])], shell=False, cwd=self.workspace.root)
        time.sleep(max(0, min(float(wait_seconds), 15)))
        return {"pid": proc.pid, "executable": executable, "started": proc.poll() is None}

    def action(self, action: str, **kwargs):
        self._require()
        import pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.15
        if action == "screenshot":
            path = kwargs.get("path", "artifacts/gui/screen.png")
            target = self.workspace._path(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            shot=pyautogui.screenshot()
            shot.save(target)
            # Attach a downscaled JPEG to the model tool result so vision-capable models can inspect it.
            preview=shot.copy(); preview.thumbnail((1280, 900))
            buffer=io.BytesIO(); preview.convert("RGB").save(buffer,format="JPEG",quality=68,optimize=True)
            encoded=base64.b64encode(buffer.getvalue()).decode("ascii")
            return {"path": str(target.relative_to(self.workspace.root)), "size": list(pyautogui.size()), "_image_data_url":"data:image/jpeg;base64,"+encoded}
        if action == "click":
            x, y = int(kwargs["x"]), int(kwargs["y"])
            button=kwargs.get("button","left")
            if button not in {"left","right","middle"}: raise GUIError("Unsupported mouse button")
            pyautogui.click(x, y, clicks=max(1, min(int(kwargs.get("clicks", 1)), 2)), button=button)
            return {"action": action, "x": x, "y": y, "button":button}
        if action == "move":
            x,y=int(kwargs["x"]),int(kwargs["y"])
            pyautogui.moveTo(x,y,duration=max(0,min(float(kwargs.get("duration",0.2)),2)))
            return {"action":action,"x":x,"y":y}
        if action == "drag":
            x1,y1,x2,y2=(int(kwargs[k]) for k in ("x","y","end_x","end_y"))
            pyautogui.moveTo(x1,y1); pyautogui.dragTo(x2,y2,duration=max(0.1,min(float(kwargs.get("duration",0.4)),3)),button="left")
            return {"action":action,"from":[x1,y1],"to":[x2,y2]}
        if action == "press":
            key=str(kwargs.get("key","" )).lower()
            allowed={"enter","tab","esc","space","backspace","delete","up","down","left","right","home","end","f1","f2","f3","f4","f5","f6","f7","f8","f9","f10","f11","f12"}
            if key not in allowed: raise GUIError("Unsupported key")
            pyautogui.press(key); return {"action":action,"key":key}
        if action == "type":
            text = str(kwargs.get("text", ""))
            if len(text) > 2000: raise GUIError("Text input limit is 2000 characters per action")
            pyautogui.write(text, interval=0.01)
            return {"action": action, "characters": len(text)}
        if action == "hotkey":
            keys = kwargs.get("keys", [])
            allowed = {"ctrl", "alt", "shift", "win", "enter", "tab", "esc", "space", "backspace", "delete", "up", "down", "left", "right", "home", "end", "f5"}
            if not keys or len(keys) > 4 or any(str(k).lower() not in allowed for k in keys):
                raise GUIError("Hotkey contains unsupported keys")
            pyautogui.hotkey(*[str(k).lower() for k in keys])
            return {"action": action, "keys": keys}
        if action == "scroll":
            amount = max(-10, min(int(kwargs.get("amount", 0)), 10))
            pyautogui.scroll(amount, x=kwargs.get("x"), y=kwargs.get("y"))
            return {"action": action, "amount": amount}
        raise GUIError("Supported actions: screenshot, click, type, hotkey, scroll")
