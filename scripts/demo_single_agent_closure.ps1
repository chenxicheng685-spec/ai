param(
    [string]$BaseUrl = "http://127.0.0.1:8000",
    [string]$TaskId = "task-demo-closure-001",
    [string]$Topic = "大语言模型在医疗诊断中的应用",
    [string]$Language = "zh",
    [int]$MaxReferences = 10,
    [int]$SearchDepth = 8
)

$ErrorActionPreference = "Stop"

function Write-Section {
    param([string]$Text)
    Write-Host ""
    Write-Host "=== $Text ===" -ForegroundColor Cyan
}

Write-Section "1) Health"
$health = Invoke-RestMethod -Method Get -Uri "$BaseUrl/health"
Write-Host ("health.status: {0}" -f $health.status) -ForegroundColor Green

Write-Section "2) MCP tools"
$tools = Invoke-RestMethod -Method Get -Uri "$BaseUrl/mcp/tools"
$toolNames = @($tools.tools | ForEach-Object { $_.name })
Write-Host ("tools.count: {0}" -f $toolNames.Count)
Write-Host ("contains agent.generate_report: {0}" -f ($toolNames -contains "agent.generate_report"))

Write-Section "3) MCP resources"
$resources = Invoke-RestMethod -Method Get -Uri "$BaseUrl/mcp/resources"
$resourceUris = @($resources.resources | ForEach-Object { $_.uri })
Write-Host ("resources.count: {0}" -f $resourceUris.Count)
Write-Host ("contains resource://agent/capabilities: {0}" -f ($resourceUris -contains "resource://agent/capabilities"))

Write-Section "4) Read agent capabilities"
$capRequest = @{
    uri = "resource://agent/capabilities"
} | ConvertTo-Json
$cap = Invoke-RestMethod -Method Post -Uri "$BaseUrl/mcp/resources/read" -ContentType "application/json; charset=utf-8" -Body $capRequest
Write-Host ("entrySkill: {0}" -f $cap.content.entrySkill) -ForegroundColor Green
Write-Host ("mode: {0}" -f $cap.content.mode)

Write-Section "5) Run full pipeline via MCP skill"
$generatePayload = @{
    tool = "agent.generate_report"
    arguments = @{
        taskId = $TaskId
        topic = $Topic
        language = $Language
        maxReferences = $MaxReferences
        searchDepth = $SearchDepth
        useExternalKnowledge = $true
    }
} | ConvertTo-Json -Depth 8

$result = Invoke-RestMethod -Method Post -Uri "$BaseUrl/mcp/call" -ContentType "application/json; charset=utf-8" -Body $generatePayload
$response = $result.result

$outputDir = Join-Path $PSScriptRoot "..\data\eval\reports"
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null
$outputPath = Join-Path $outputDir "demo_generate_latest.json"
$response | ConvertTo-Json -Depth 20 | Out-File -Encoding utf8 $outputPath

Write-Section "6) Demo summary"
Write-Host ("taskId: {0}" -f $response.taskId)
Write-Host ("status: {0}" -f $response.status) -ForegroundColor Green
Write-Host ("referenceCount: {0}" -f $response.referenceCount)
Write-Host ("groundedRatio: {0}" -f $response.groundingValidation.groundedRatio)
Write-Host ("retrievalStopReason: {0}" -f $response.strategyAudit.retrievalStopReason)
Write-Host ("retrievalDecisions: {0}" -f $response.strategyAudit.retrieval.Count)
Write-Host ("evidenceDecisions: {0}" -f $response.strategyAudit.evidence.Count)
Write-Host ("saved: {0}" -f (Resolve-Path $outputPath))
