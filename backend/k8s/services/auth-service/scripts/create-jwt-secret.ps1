param(
    [string]$Namespace = "knowledgebase",
    [string]$PrivateKeyPath = "..\..\..\auth-service\configs\keys\private.pem",
    [string]$PublicKeyPath = "..\..\..\auth-service\configs\keys\public.pem"
)

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$privateKey = Resolve-Path (Join-Path $scriptDir $PrivateKeyPath)
$publicKey = Resolve-Path (Join-Path $scriptDir $PublicKeyPath)

kubectl create secret generic auth-service-jwt `
    --from-file="private.pem=$privateKey" `
    --from-file="public.pem=$publicKey" `
    -n $Namespace `
    --dry-run=client -o yaml | kubectl apply -f -

Write-Host "auth-service-jwt secret applied in namespace $Namespace"
