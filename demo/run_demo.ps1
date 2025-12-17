# ==============================================================================
# KYCC API Demo Script - Test Complete Application Flow
# ==============================================================================
# This script demonstrates the full KYCC credit scoring pipeline:
# 1. Health check
# 2. Create sample parties (companies)
# 3. Create relationships (supply chain links)
# 4. Run credit scoring
# 5. View results and statistics
# ==============================================================================

$BaseUrl = "http://localhost:8000"

Write-Host "`n" -NoNewline
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "  KYCC Credit Scoring Platform - Full Demo" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# ------------------------------------------------------------------------------
# Step 1: Health Check
# ------------------------------------------------------------------------------
Write-Host "`n[1/10] Health Check" -ForegroundColor Yellow
Write-Host "-" * 50
try {
    $health = Invoke-RestMethod -Uri "$BaseUrl/" -Method Get
    Write-Host "  Status: " -NoNewline
    Write-Host $health.status -ForegroundColor Green
    Write-Host "  Version: $($health.version)"
    Write-Host "  Docs: $BaseUrl$($health.docs)"
} catch {
    Write-Host "  ERROR: Backend not running! Start with: cd backend; uvicorn main:app --reload" -ForegroundColor Red
    exit 1
}

# ------------------------------------------------------------------------------
# Step 2: Check Current Stats (Before Adding Data)
# ------------------------------------------------------------------------------
Write-Host "`n[2/10] Current System Statistics" -ForegroundColor Yellow
Write-Host "-" * 50
$stats = Invoke-RestMethod -Uri "$BaseUrl/api/stats" -Method Get
Write-Host "  Total Parties: $($stats.total_parties)"
Write-Host "  Total Relationships: $($stats.total_relationships)"
Write-Host "  Scores Computed: $($stats.credit_scoring.total_scores_computed)"

# ------------------------------------------------------------------------------
# Step 3: Create Sample Parties (Suppliers, Manufacturers, Distributors)
# ------------------------------------------------------------------------------
Write-Host "`n[3/10] Creating Sample Parties (Supply Chain Companies)" -ForegroundColor Yellow
Write-Host "-" * 50

$parties = @(
    @{
        name = "Demo Raw Materials Supplier"
        party_type = "supplier"
        tax_id = "TAX-DEMO-SUP-001"
        kyc_verified = 1
        external_id = "DEMO-SUP-001"
    },
    @{
        name = "Demo Electronics Manufacturer"
        party_type = "manufacturer"
        tax_id = "TAX-DEMO-MFG-001"
        kyc_verified = 1
        external_id = "DEMO-MFG-001"
    },
    @{
        name = "Demo Regional Distributor"
        party_type = "distributor"
        tax_id = "TAX-DEMO-DIST-001"
        kyc_verified = 1
        external_id = "DEMO-DIST-001"
    },
    @{
        name = "Demo Retail Store Chain"
        party_type = "retailer"
        tax_id = "TAX-DEMO-RET-001"
        kyc_verified = 1
        external_id = "DEMO-RET-001"
    }
)

$createdPartyIds = @()

foreach ($party in $parties) {
    try {
        $body = $party | ConvertTo-Json
        $result = Invoke-RestMethod -Uri "$BaseUrl/api/parties" -Method Post -Body $body -ContentType "application/json"
        Write-Host "  Created: $($result.name) (ID: $($result.id), Type: $($result.party_type))" -ForegroundColor Green
        $createdPartyIds += $result.id
    } catch {
        $errorMsg = $_.ErrorDetails.Message | ConvertFrom-Json -ErrorAction SilentlyContinue
        if ($errorMsg.detail -like "*already exists*") {
            Write-Host "  Exists: $($party.name) - Skipping" -ForegroundColor Yellow
            # Try to find the existing party
            $allParties = Invoke-RestMethod -Uri "$BaseUrl/api/parties" -Method Get
            $existing = $allParties | Where-Object { $_.tax_id -eq $party.tax_id }
            if ($existing) {
                $createdPartyIds += $existing.id
            }
        } else {
            Write-Host "  Error creating $($party.name): $($_.Exception.Message)" -ForegroundColor Red
        }
    }
}

# ------------------------------------------------------------------------------
# Step 4: Create Supply Chain Relationships
# ------------------------------------------------------------------------------
Write-Host "`n[4/10] Creating Supply Chain Relationships" -ForegroundColor Yellow
Write-Host "-" * 50

if ($createdPartyIds.Count -ge 4) {
    $relationships = @(
        @{
            from_party_id = $createdPartyIds[0]  # Supplier
            to_party_id = $createdPartyIds[1]     # Manufacturer
            relationship_type = "supplies_to"
        },
        @{
            from_party_id = $createdPartyIds[1]  # Manufacturer
            to_party_id = $createdPartyIds[2]     # Distributor
            relationship_type = "supplies_to"
        },
        @{
            from_party_id = $createdPartyIds[2]  # Distributor
            to_party_id = $createdPartyIds[3]     # Retailer
            relationship_type = "distributes_to"
        }
    )

    foreach ($rel in $relationships) {
        try {
            $body = $rel | ConvertTo-Json
            $result = Invoke-RestMethod -Uri "$BaseUrl/api/relationships" -Method Post -Body $body -ContentType "application/json"
            Write-Host "  Created: Party $($rel.from_party_id) --[$($rel.relationship_type)]--> Party $($rel.to_party_id)" -ForegroundColor Green
        } catch {
            $errorMsg = $_.ErrorDetails.Message | ConvertFrom-Json -ErrorAction SilentlyContinue
            if ($errorMsg.detail -like "*already exists*") {
                Write-Host "  Exists: $($rel.from_party_id) -> $($rel.to_party_id) - Skipping" -ForegroundColor Yellow
            } else {
                Write-Host "  Error: $($_.Exception.Message)" -ForegroundColor Red
            }
        }
    }
} else {
    Write-Host "  Skipping - Not enough parties created" -ForegroundColor Yellow
}

# ------------------------------------------------------------------------------
# Step 5: View Party Network Graph
# ------------------------------------------------------------------------------
Write-Host "`n[5/10] Viewing Supply Chain Network" -ForegroundColor Yellow
Write-Host "-" * 50

if ($createdPartyIds.Count -ge 1) {
    $partyId = $createdPartyIds[0]
    try {
        $network = Invoke-RestMethod -Uri "$BaseUrl/api/parties/$partyId/network?direction=downstream&depth=10" -Method Get
        Write-Host "  Network for Party $partyId (downstream):"
        Write-Host "    Nodes: $($network.nodes.Count) companies in network"
        Write-Host "    Edges: $($network.edges.Count) supply chain links"
        if ($network.nodes) {
            foreach ($node in $network.nodes | Select-Object -First 5) {
                Write-Host "      - $($node.name) ($($node.party_type))" -ForegroundColor Cyan
            }
        }
    } catch {
        Write-Host "  Could not fetch network: $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

# ------------------------------------------------------------------------------
# Step 6: Run Credit Scoring (MAIN FEATURE!)
# ------------------------------------------------------------------------------
Write-Host "`n[6/10] Running Credit Scoring - THE MAIN FEATURE!" -ForegroundColor Yellow
Write-Host "-" * 50

# Score multiple test parties
$scoringTests = @(
    @{ party_id = "P-00001"; name = "National Wholesale Ltd" },
    @{ party_id = "P-00010"; name = "Pacific Manufacturing" },
    @{ party_id = "P-00020"; name = "Regional Supplies Inc" }
)

foreach ($test in $scoringTests) {
    try {
        $url = "$BaseUrl/api/scoring/run?party_id=$($test.party_id)&name=$($test.name)&accounts=3&transactions_per_account=10&start_days_ago=90&currency=USD&persist=true"
        $score = Invoke-RestMethod -Uri $url -Method Get
        
        Write-Host "`n  Party: $($test.name) ($($test.party_id))" -ForegroundColor Cyan
        Write-Host "  ----------------------------------------"
        
        # Display score with color based on band
        $band = $score.band
        $bandColor = switch ($band) {
            "excellent" { "Green" }
            "good" { "Cyan" }
            "fair" { "Yellow" }
            "poor" { "Red" }
            default { "White" }
        }
        
        Write-Host "    Credit Score: " -NoNewline
        Write-Host "$($score.total_score)" -ForegroundColor $bandColor -NoNewline
        Write-Host " ($band)" -ForegroundColor $bandColor
        
        Write-Host "    Decision: $($score.decision)"
        Write-Host "    Confidence: $([math]::Round($score.confidence * 100, 1))%"
        
        if ($score.components) {
            Write-Host "    Score Components:"
            Write-Host "      - KYC Score: $($score.components.kyc_score)"
            Write-Host "      - Transaction Score: $($score.components.transaction_score)"
            Write-Host "      - Network Score: $($score.components.network_score)"
        }
    } catch {
        Write-Host "  Error scoring $($test.name): $($_.Exception.Message)" -ForegroundColor Red
    }
}

# ------------------------------------------------------------------------------
# Step 7: Get Scoring History
# ------------------------------------------------------------------------------
Write-Host "`n[7/10] Viewing Scoring History" -ForegroundColor Yellow
Write-Host "-" * 50

if ($createdPartyIds.Count -ge 1) {
    $partyId = $createdPartyIds[0]
    try {
        $history = Invoke-RestMethod -Uri "$BaseUrl/api/scoring/history/$partyId?limit=5" -Method Get
        Write-Host "  History for Party $partyId:"
        Write-Host "    Total scores: $($history.count)"
        foreach ($s in $history.scores | Select-Object -First 3) {
            Write-Host "      Score: $($s.score) ($($s.band)) - $($s.computed_at)"
        }
    } catch {
        Write-Host "  No scoring history found (party may not have been scored yet)" -ForegroundColor Yellow
    }
}

# ------------------------------------------------------------------------------
# Step 8: View Audit Log
# ------------------------------------------------------------------------------
Write-Host "`n[8/10] Audit Log (Compliance Tracking)" -ForegroundColor Yellow
Write-Host "-" * 50

try {
    $audit = Invoke-RestMethod -Uri "$BaseUrl/api/scoring/audit?limit=5" -Method Get
    Write-Host "  Recent scoring operations: $($audit.count)"
    foreach ($log in $audit.logs | Select-Object -First 3) {
        Write-Host "    [$($log.timestamp)] Party $($log.party_id): $($log.action)"
    }
} catch {
    Write-Host "  No audit logs yet" -ForegroundColor Yellow
}

# ------------------------------------------------------------------------------
# Step 9: View Active Scorecard Configuration
# ------------------------------------------------------------------------------
Write-Host "`n[9/10] Active Scorecard Model" -ForegroundColor Yellow
Write-Host "-" * 50

try {
    $scorecard = Invoke-RestMethod -Uri "$BaseUrl/api/scoring/active" -Method Get
    Write-Host "  Version: $($scorecard.version)"
    Write-Host "  Source: $($scorecard.source)"
    Write-Host "  Base Score: $($scorecard.base_score)"
    if ($scorecard.weights) {
        Write-Host "  Feature Weights:"
        $scorecard.weights.PSObject.Properties | Select-Object -First 5 | ForEach-Object {
            Write-Host "    - $($_.Name): $($_.Value)"
        }
    }
} catch {
    Write-Host "  Could not fetch scorecard config" -ForegroundColor Yellow
}

# ------------------------------------------------------------------------------
# Step 10: Final Statistics
# ------------------------------------------------------------------------------
Write-Host "`n[10/10] Final System Statistics" -ForegroundColor Yellow
Write-Host "-" * 50

$finalStats = Invoke-RestMethod -Uri "$BaseUrl/api/stats" -Method Get
Write-Host "  Total Parties: $($finalStats.total_parties)"
Write-Host "  Total Relationships: $($finalStats.total_relationships)"
Write-Host "  Parties by Type:"
$finalStats.parties_by_type.PSObject.Properties | ForEach-Object {
    if ($_.Value -gt 0) {
        Write-Host "    - $($_.Name): $($_.Value)"
    }
}
Write-Host "`n  Credit Scoring Stats:"
Write-Host "    - Total Scores Computed: $($finalStats.credit_scoring.total_scores_computed)"
if ($finalStats.credit_scoring.average_credit_score) {
    Write-Host "    - Average Credit Score: $($finalStats.credit_scoring.average_credit_score)"
}
Write-Host "    - Score Distribution:"
$finalStats.credit_scoring.score_distribution.PSObject.Properties | ForEach-Object {
    if ($_.Value -gt 0) {
        Write-Host "      $($_.Name): $($_.Value)"
    }
}

# ==============================================================================
# Summary
# ==============================================================================
Write-Host "`n"
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "  Demo Complete!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""
Write-Host "  Next Steps:" -ForegroundColor Yellow
Write-Host "    1. Open API Docs: $BaseUrl/docs"
Write-Host "    2. View all parties: $BaseUrl/api/parties"
Write-Host "    3. View relationships: $BaseUrl/api/relationships"
Write-Host "    4. Run scoring: $BaseUrl/api/scoring/run?party_id=P-00001"
Write-Host "    5. View stats: $BaseUrl/api/stats"
Write-Host ""
Write-Host "  Frontend (if running): http://localhost:8501"
Write-Host ""
