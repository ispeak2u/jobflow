$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$env:USERPROFILE\Desktop\TalentFlow.lnk")
$Shortcut.TargetPath = "$PSScriptRoot\start_talentflow.bat"
$Shortcut.WorkingDirectory = $PSScriptRoot
$Shortcut.IconLocation = "$PSScriptRoot\talentflow.ico"
$Shortcut.Description = "Launch TalentFlow Job Search App"
$Shortcut.WindowStyle = 1
$Shortcut.Save()
Write-Host "TalentFlow shortcut created on Desktop!"
