@echo off
cd /d "%~dp0"
python -m src.main -i tests/server.conf -o output.yaml