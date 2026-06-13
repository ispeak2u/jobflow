$WshShell = New-Object -ComObject WScript.Shell
$DesktopPath = $WshShell.SpecialFolders("Desktop")
$Shortcut = $WshShell.CreateShortcut("$DesktopPath\JobFlow.lnk")
$Shortcut.TargetPath = "$PSScriptRoot\start_jobflow.bat"
$Shortcut.WorkingDirectory = $PSScriptRoot
$Shortcut.IconLocation = "$PSScriptRoot\jobflow.ico"
$Shortcut.Description = "Launch JobFlow Job Search App"
$Shortcut.WindowStyle = 1
$Shortcut.Save()
Write-Host "JobFlow shortcut created on Desktop!"
