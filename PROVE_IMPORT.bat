@echo off
rem Double-click this file to prove the import on YOUR export (restart ticket 3).
rem
rem It makes a brand-new workspace under workspace\prove-import\, imports your
rem export once, imports it again, and checks the second import added nothing.
rem Your everyday workspace is not touched, and your export is only ever read.
rem The result is saved as numbers only (no titles, no file names) in
rem docs\evaluation\IMPORT_REAL.json, which is safe to commit.
rem It uses ke.toml to find your export ([[raw_roots]]).

setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Python isn't set up for this project yet. Double-click TEST_EVERYTHING.bat once
    echo first; it sets everything up. Then double-click this file again.
    pause
    exit /b 1
)

set CONFIG=
if exist "ke.toml" set CONFIG=--config ke.toml
echo Importing your export twice into a fresh workspace. This takes a few minutes...
".venv\Scripts\python.exe" -m knowledge_engine.devtools.prove_import %CONFIG%
pause
