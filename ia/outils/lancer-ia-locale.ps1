<#
  lancer-ia-locale.ps1 — ouvre Claude Code branche sur l'IA locale (Qwen3.8-27B via Ollama).

  Usage :   .\lancer-ia-locale.ps1              # session interactive
            .\lancer-ia-locale.ps1 -Test        # test rapide sans interface (une question, une reponse)
            .\lancer-ia-locale.ps1 -Prompt "…"  # une question en mode non interactif

  Ce que ca fait :
   - pointe Claude Code sur Ollama (protocole Anthropic, port 11434), modele osatopia-coder ;
   - se place dans D:\Dofus Osatopia\ia\archives\ia-locale\poste : c'est LA que vit le CLAUDE.md compact du modele local
     (le gros CLAUDE.md du projet n'est pas charge) et les permissions restreintes (.claude\settings.json) ;
   - ne charge QUE le MCP ia-osatopia (base de connaissances + delegation), pas les autres serveurs
     (Discord, cloud, etc.) : moins de contexte, aucun quota consomme par erreur.
#>
param(
    [switch]$Test,
    [string]$Prompt = ""
)
$ErrorActionPreference = 'Stop'
$poste = Join-Path (Split-Path -Parent $PSScriptRoot) 'poste'
$mcp   = Join-Path $poste 'mcp.json'

# Ollama doit repondre
try { $v = Invoke-RestMethod 'http://127.0.0.1:11434/api/version' -TimeoutSec 3 } catch { throw "Ollama ne repond pas sur 127.0.0.1:11434 : lance-le d'abord." }
Write-Host "Ollama $($v.version) — modele osatopia-coder (Qwen3.8-27B, contexte 64K)" -ForegroundColor Cyan

$env:ANTHROPIC_BASE_URL   = 'http://localhost:11434'
$env:ANTHROPIC_AUTH_TOKEN = 'ollama'
$env:ANTHROPIC_API_KEY    = ''
$env:CLAUDE_CODE_ATTRIBUTION_HEADER = '0'
# Le modele local a 65 536 tokens de contexte : sans ca, Claude Code croit en avoir 200 000 et ne compacte jamais a temps.
$env:CLAUDE_CODE_MAX_CONTEXT_TOKENS = '65536'
# Et la sortie plafonnee : Claude Code demande 32 000 tokens de reponse par defaut, qu'Ollama retire du contexte
# disponible pour le prompt (« Prompt is too long » des 33K de contexte).
$env:CLAUDE_CODE_MAX_OUTPUT_TOKENS = '8192'

Set-Location $poste
$commun = @('--model', 'osatopia-coder', '--mcp-config', $mcp, '--strict-mcp-config')

if ($Test) { $Prompt = "Reponds uniquement par : OK, IA locale prete. Puis appelle l'outil lister_connaissance et cite le nom de la premiere recette." }
if ($Prompt) {
    & claude @commun -p $Prompt
} else {
    Write-Host "Session locale : CLAUDE.md = $poste\CLAUDE.md ; MCP = ia-osatopia seul ; VM interdite." -ForegroundColor DarkGray
    & claude @commun
}
