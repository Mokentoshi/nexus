$ErrorActionPreference='Stop'
$bin=Join-Path $PWD '.venv/Lib/site-packages/pgserver/pginstall/bin'
$temp=New-Item -ItemType Directory -Path (Join-Path $PWD ('.tools/db-'+[guid]::NewGuid().ToString('N')))
$key=[guid]::NewGuid().ToString('N')
$prev=$env:DATABASE_URL
try {
 $key | Set-Content -Encoding ascii "$temp/pw"
 & "$bin/initdb.exe" -D "$temp/pg" --locale=C --encoding=UTF8 --auth=scram-sha-256 --pwfile="$temp/pw" -U nexus
 if ($LASTEXITCODE) {throw 'Init failed'}
 $proc=Start-Process -FilePath "$bin/pg_ctl.exe" -WindowStyle Hidden -PassThru -ArgumentList "start -D `"$temp/pg`" -o `"-h 127.0.0.1 -p 56491`" -l `"$temp/pg.log`" -w"
 $proc.WaitForExit()
 if ($proc.ExitCode) {throw 'Database failed to start'}
 $env:DATABASE_URL="postgresql+psycopg://nexus:$key@127.0.0.1:56491/postgres"
 try {python -m scripts.test_postgres
 if ($LASTEXITCODE) {throw 'Test failed'}} finally {& "$bin/pg_ctl.exe" stop -D "$temp/pg" -w}
} finally {
 $env:DATABASE_URL=$prev
 Remove-Item -LiteralPath "$temp/pw"
}
