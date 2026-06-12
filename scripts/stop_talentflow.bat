@echo off
echo Stopping TalentFlow...
taskkill /FI "WINDOWTITLE eq TalentFlow Backend*" /F
taskkill /FI "WINDOWTITLE eq TalentFlow Frontend*" /F
echo TalentFlow stopped.
