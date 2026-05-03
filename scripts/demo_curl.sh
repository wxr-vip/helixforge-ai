#!/usr/bin/env bash
set -euo pipefail

API=${API:-http://localhost:8000}

project_json=$(curl -s -X POST "$API/api/projects" \
  -H 'Content-Type: application/json' \
  -d '{
    "name":"Demo soluble scaffold",
    "description":"Safe educational in-silico design run",
    "genome_context":"ATGGCCGCTGAACTGCTGAAACCGGCTGCTGCTTAA",
    "target_function":"stable soluble enzyme-like scaffold for educational demo"
  }')

project_id=$(python -c 'import json,sys; print(json.load(sys.stdin)["id"])' <<< "$project_json")

echo "created project $project_id"

curl -s -X POST "$API/api/jobs" \
  -H 'Content-Type: application/json' \
  -d "{\"project_id\":$project_id,\"length_min\":72,\"length_max\":96,\"num_candidates\":8,\"constraints\":{\"soluble\":true,\"avoid_cysteine\":true}}" | python -m json.tool
