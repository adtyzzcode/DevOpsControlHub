param([switch]$Batch)
$argsList = @(".\src\hub.py")
if ($Batch) { $argsList += "--batch" }
& .\.venv\Scripts\python.exe @argsList
