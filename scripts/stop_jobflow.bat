@echo off
echo Stopping JobFlow...
taskkill /FI "WINDOWTITLE eq JobFlow Backend*" /F
taskkill /FI "WINDOWTITLE eq JobFlow Frontend*" /F
echo JobFlow stopped.
