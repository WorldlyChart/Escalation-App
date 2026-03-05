# Escalation Recorder

**Current version:** 1.1

A simple Tkinter‑based GUI utility for capturing escalation details and the time
spent on each.  It records entries in a list and can write them out to a text
file with totals.

### Key enhancements in v1.1

* **Label renamed** to _Escalation Details_ (formerly Escalation Type).
* **File opens automatically** after saving so you can review immediately.
* **Clear and Restart** button lets you wipe the current session without
  saving any data.
* **Buttons stay grouped** inside a frame, preventing drift when the window is
  resized.
* **Versioning** is shown in the window title and appended to default output
  filenames (`_v1.1`).

### Usage

1. Ensure you have Python 3 installed (Tkinter included).
2. Run the app:

   python escalation_recorder.py

3. Enter an **Escalation Details** value and a numeric `Time (minutes)` then click **Add**.
4. Repeat until done. Click **Finish & Save** to choose where to save the text file.
5. If you need to start over without writing a file, press **Clear and Restart**; this clears the list and resets the buttons.

The saved file will list each item and include `Total items` and `Total time (minutes)` at the end.

## Packaging as an Executable

You can bundle the script into a standalone Windows executable using [PyInstaller](https://www.pyinstaller.org/):

```powershell
python -m pip install pyinstaller
python -m PyInstaller --onefile --noconsole escalation_recorder.py
```

The resulting `escalation_recorder.exe` will appear in the `dist` subdirectory. Run that directly; a Python installation is not required on machines that use the executable.

Alternatively, use the provided `build_exe.bat` helper script.
