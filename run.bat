@echo off
setlocal

if "%1"=="" goto run
if "%1"=="run" goto run
if "%1"=="test" goto test
if "%1"=="clean" goto clean

:run
python -m src.cli -i examples/web_service.cfg
goto end

:test
python -m unittest discover -s tests -v
goto end

:clean
for /d /r %%d in (__pycache__ .pytest_cache) do (
    if exist "%%d" rd /s /q "%%d"
)
if exist build rd /s /q build
if exist dist rd /s /q dist
for /d %%d in (*.egg-info) do (
    if exist "%%d" rd /s /q "%%d"
)
goto end

:end
endlocal