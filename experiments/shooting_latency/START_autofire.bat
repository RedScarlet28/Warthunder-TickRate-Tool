@echo off
rem Auto-fire for PRIVATE custom battles only. Clicks the LEFT MOUSE BUTTON at random 1-2 s gaps.
rem Start the recorders (START_..._.bat) and War Thunder before this.
rem F8 = start/pause firing, Ctrl+Shift+F9 = quit.
rem If War Thunder runs as administrator, this restarts itself as administrator (accept the UAC prompt).
cd /d "%~dp0"
python "%~dp0auto_fire.py" %*
pause
