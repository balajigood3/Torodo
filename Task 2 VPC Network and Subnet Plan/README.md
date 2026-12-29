# Task 2: VPC Network and Subnet Plan

## Submission status

This package contains a complete paper design for Jharokha Tickets Pvt Ltd: 1 cloud aggregate, 4 VPCs, 12 tier blocks, 27 subnets, 27 route-table attachments, a normalized list of all 16 existing-network rows, an architecture diagram, and three-year growth analysis.

**Important validation limitation:** the uploaded ZIP does not contain the official `tools/check_plan.py` or `tools/existing-hashes.json` mentioned in the task brief. It contains `tools/validate_plan.py` instead. Therefore an official `38 PASS, 0 FAIL` result cannot honestly be claimed from the supplied files. The included validator was run against the final plan and reports **90 PASS, 0 FAIL**. The exact output is retained in `VALIDATION-OUTPUT.txt`. Obtain the original missing checker from Torodo before representing this as an official checker result.

## Files

- `existing-networks-normalised.csv` — all 16 IDs retained, with CIDRs normalized.
- `network-plan.json` — aggregate, VPCs, tier blocks, subnets, and route tables.
- `ADDRESS-PLAN.md` — address/capacity tables, tier allocations, routes, growth, and future-region placement.
- `network-diagram.svg` — architecture overview.
- `capacity.csv`, `existing-networks.csv`, `required-flows.csv`, `NETWORK-REQUIREMENTS.md` — supplied source inputs, retained.
- `network-plan.template.json`, `existing-networks-normalised.template.csv`, `START-HERE.md` — supplied templates and brief, retained.
- `tools/validate_plan.py` — validator present in the uploaded kit.
- `VALIDATION-OUTPUT.txt` — full output from the final validator run.

## Run the included validator

From this directory:

```bash
python tools/validate_plan.py network-plan.json existing-networks-normalised.csv
```

Expected final line:

```text
90 PASS, 0 FAIL
```

This is the included independent validator's result, not the missing official Torodo checker's result.

## Five review questions

1. **Why treat the retired lab and reserved partner block as in use?** EX07 is marked retired, but the source notes say the office firewall continues routing it until 31 March 2027. EX06 is reserved by the payments partner for planned 2027 use. Both are therefore excluded from the cloud aggregate. The planned Mumbai office range is also excluded.
2. **How many usable addresses are in /28 and /27?** The provider reserves five addresses. `/28`: 16 − 5 = **11 usable**. `/27`: 32 − 5 = **27 usable**.
3. **What fails if prod route tables send the whole aggregate to TGW?** The isolation checks for staging-to-prod/DR, prod-app-to-DR-data, and prod-data-to-DR-app would fail because TGW forwards the route and would expose destinations beyond the explicitly approved flows. This is a security issue because a broad aggregate route creates unintended private reachability across environment and tier boundaries.
4. **Do the ADDRESS-PLAN numbers come from the plan file?** The subnet CIDRs and route-table entries are sourced from `network-plan.json`; peak host counts come from `capacity.csv`; normalized exclusions come from `existing-networks-normalised.csv`. The address-plan table is generated/documented from those inputs, not from assumed example values.
5. **Was the checker output captured after the last change?** Yes for the included `tools/validate_plan.py`: the final plan and normalized CSV were validated, and the resulting complete output is saved in `VALIDATION-OUTPUT.txt`. It is not possible to claim the missing official checker's 38-test output.

## Share and resubmit

Upload this ZIP or its extracted folder to a public GitHub repository or Google Drive folder. Set access to **Anyone with the link**, then test the copied URL in a private/incognito browser window. Paste that public URL into the Task 2 dashboard. A local `sandbox:/mnt/data/...` file link is not a public GitHub/Drive share link.
