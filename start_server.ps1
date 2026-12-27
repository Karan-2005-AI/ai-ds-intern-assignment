$ErrorActionPreference = "Stop"
# Starts the local model server (llama.cpp). Run once, leave the window open.
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$server = Join-Path $root "bin\llama-server.exe"
$model  = Join-Path $root "models\qwen2.5-1.5b-instruct-q4_k_m.gguf"
$threads = [Environment]::ProcessorCount
& $server -m $model --host 127.0.0.1 --port 8080 -c 4096 -t $threads --no-webui
