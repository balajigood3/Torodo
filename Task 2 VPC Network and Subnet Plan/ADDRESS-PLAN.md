# Address Plan — Jharokha Tickets Pvt Ltd

**Scope:** paper design only; no cloud resources are created. All values below are derived from the supplied CSVs and requirements.

## Aggregate and VPC allocation

| Scope | Region | CIDR |
|---|---|---:|
| Cloud aggregate | — | `10.40.0.0/14` |
| prod | in-west-1 | `10.40.0.0/16` |
| dr | in-south-1 | `10.41.0.0/16` |
| staging | in-west-1 | `10.42.0.0/17` |
| shared | in-west-1 | `10.42.128.0/20` |

The aggregate covers `10.40.0.0`–`10.43.255.255`. It avoids all 16 normalized existing network rows, including retired, reserved and planned ranges. `10.43.0.0/16` is left available inside the aggregate for a future third region.

## Tier blocks and subnet capacity

| VPC | Tier | Zone | Subnet | CIDR | Peak | Needed (ceil peak × 1.3) | Usable (addresses − 5) |
|---|---|---|---|---|---:|---:|---:|
| prod | public | a | `prod-public-a` | `10.40.0.0/26` | 40 | 52 | 59 |
| prod | public | b | `prod-public-b` | `10.40.0.64/26` | 40 | 52 | 59 |
| prod | public | c | `prod-public-c` | `10.40.0.128/26` | 40 | 52 | 59 |
| prod | app | a | `prod-app-a` | `10.40.16.0/22` | 410 | 533 | 1019 |
| prod | app | b | `prod-app-b` | `10.40.20.0/22` | 410 | 533 | 1019 |
| prod | app | c | `prod-app-c` | `10.40.24.0/22` | 410 | 533 | 1019 |
| prod | data | a | `prod-data-a` | `10.40.32.0/27` | 18 | 24 | 27 |
| prod | data | b | `prod-data-b` | `10.40.32.32/27` | 18 | 24 | 27 |
| prod | data | c | `prod-data-c` | `10.40.32.64/27` | 18 | 24 | 27 |
| dr | public | a | `dr-public-a` | `10.41.0.0/27` | 20 | 26 | 27 |
| dr | public | b | `dr-public-b` | `10.41.0.32/27` | 20 | 26 | 27 |
| dr | app | a | `dr-app-a` | `10.41.16.0/23` | 194 | 253 | 507 |
| dr | app | b | `dr-app-b` | `10.41.18.0/23` | 194 | 253 | 507 |
| dr | data | a | `dr-data-a` | `10.41.32.0/27` | 18 | 24 | 27 |
| dr | data | b | `dr-data-b` | `10.41.32.32/27` | 18 | 24 | 27 |
| staging | public | a | `staging-public-a` | `10.42.0.0/28` | 8 | 11 | 11 |
| staging | public | b | `staging-public-b` | `10.42.0.16/28` | 8 | 11 | 11 |
| staging | app | a | `staging-app-a` | `10.42.16.0/25` | 60 | 78 | 123 |
| staging | app | b | `staging-app-b` | `10.42.16.128/25` | 60 | 78 | 123 |
| staging | data | a | `staging-data-a` | `10.42.32.0/28` | 6 | 8 | 11 |
| staging | data | b | `staging-data-b` | `10.42.32.16/28` | 6 | 8 | 11 |
| shared | public | a | `shared-public-a` | `10.42.128.0/28` | 4 | 6 | 11 |
| shared | public | b | `shared-public-b` | `10.42.128.16/28` | 4 | 6 | 11 |
| shared | vpn | a | `shared-vpn-a` | `10.42.129.0/27` | 9 | 12 | 27 |
| shared | vpn | b | `shared-vpn-b` | `10.42.129.32/27` | 9 | 12 | 27 |
| shared | tools | a | `shared-tools-a` | `10.42.132.0/24` | 120 | 156 | 251 |
| shared | tools | b | `shared-tools-b` | `10.42.133.0/24` | 120 | 156 | 251 |

### Tier-block allocation

| VPC | Tier | Tier block |
|---|---|---|
| prod | public | `10.40.0.0/24` |
| prod | app | `10.40.16.0/20` |
| prod | data | `10.40.32.0/25` |
| dr | public | `10.41.0.0/26` |
| dr | app | `10.41.16.0/22` |
| dr | data | `10.41.32.0/26` |
| staging | public | `10.42.0.0/26` |
| staging | app | `10.42.16.0/23` |
| staging | data | `10.42.32.0/26` |
| shared | public | `10.42.128.0/27` |
| shared | vpn | `10.42.129.0/26` |
| shared | tools | `10.42.132.0/23` |

Prod has 65,536 addresses in its `/16`. The three allocated tier blocks occupy 256 + 4,096 + 128 = 4,480 addresses. Therefore **61,056 addresses remain unallocated** in prod, including ample room for a future fourth zone (subject to a deliberate tier-block extension and route/security review).

## Growth analysis

Assumption: the required demand (the 130%-buffered current need) grows by 40% each year. The table shows `current needed × 1.4^year`; usable capacity remains fixed. A subnet is full when projected demand exceeds usable capacity.

| Subnet | Usable | Current needed | Year 1 demand | Year 2 demand | Year 3 demand | First full year |
|---|---:|---:|---:|---:|---:|---|
| `prod-public-a` | 59 | 52 | 72.8 | 101.9 | 142.7 | Year 1 |
| `prod-public-b` | 59 | 52 | 72.8 | 101.9 | 142.7 | Year 1 |
| `prod-public-c` | 59 | 52 | 72.8 | 101.9 | 142.7 | Year 1 |
| `prod-app-a` | 1019 | 533 | 746.2 | 1044.7 | 1462.6 | Year 2 |
| `prod-app-b` | 1019 | 533 | 746.2 | 1044.7 | 1462.6 | Year 2 |
| `prod-app-c` | 1019 | 533 | 746.2 | 1044.7 | 1462.6 | Year 2 |
| `prod-data-a` | 27 | 24 | 33.6 | 47.0 | 65.9 | Year 1 |
| `prod-data-b` | 27 | 24 | 33.6 | 47.0 | 65.9 | Year 1 |
| `prod-data-c` | 27 | 24 | 33.6 | 47.0 | 65.9 | Year 1 |
| `dr-public-a` | 27 | 26 | 36.4 | 51.0 | 71.3 | Year 1 |
| `dr-public-b` | 27 | 26 | 36.4 | 51.0 | 71.3 | Year 1 |
| `dr-app-a` | 507 | 253 | 354.2 | 495.9 | 694.2 | Year 3 |
| `dr-app-b` | 507 | 253 | 354.2 | 495.9 | 694.2 | Year 3 |
| `dr-data-a` | 27 | 24 | 33.6 | 47.0 | 65.9 | Year 1 |
| `dr-data-b` | 27 | 24 | 33.6 | 47.0 | 65.9 | Year 1 |
| `staging-public-a` | 11 | 11 | 15.4 | 21.6 | 30.2 | Year 1 |
| `staging-public-b` | 11 | 11 | 15.4 | 21.6 | 30.2 | Year 1 |
| `staging-app-a` | 123 | 78 | 109.2 | 152.9 | 214.0 | Year 2 |
| `staging-app-b` | 123 | 78 | 109.2 | 152.9 | 214.0 | Year 2 |
| `staging-data-a` | 11 | 8 | 11.2 | 15.7 | 22.0 | Year 1 |
| `staging-data-b` | 11 | 8 | 11.2 | 15.7 | 22.0 | Year 1 |
| `shared-public-a` | 11 | 6 | 8.4 | 11.8 | 16.5 | Year 2 |
| `shared-public-b` | 11 | 6 | 8.4 | 11.8 | 16.5 | Year 2 |
| `shared-vpn-a` | 27 | 12 | 16.8 | 23.5 | 32.9 | Year 3 |
| `shared-vpn-b` | 27 | 12 | 16.8 | 23.5 | 32.9 | Year 3 |
| `shared-tools-a` | 251 | 156 | 218.4 | 305.8 | 428.1 | Year 2 |
| `shared-tools-b` | 251 | 156 | 218.4 | 305.8 | 428.1 | Year 2 |

The earliest capacity pressure is **Year 1**: prod public and data subnets, DR public and data subnets, and the /28 staging public/data subnets exceed usable capacity under the stated growth assumption. Capacity expansion should therefore be planned before Year 1; this growth exercise is a warning, not a claim that the fixed subnet design can sustain three years unchanged.

## Route design summary

- Public subnets use `igw`; private app subnets use NAT. Prod and DR app subnets use the NAT gateway in their own zone. Staging and shared use `nat-a` to reduce cost.
- Data subnets have no default route.
- Prod and DR data tiers exchange only the opposite data-tier block over `peer-prod-dr`. No app subnet uses the peering route.
- Prod app reaches the payments partner only through `pcx-payments`; staging has no private route to that partner.
- Explicit office, venue, VPN, monitoring and tools routes use `tgw` only where required by `required-flows.csv`.
- Route tables are attached one per subnet. Implicit local VPC routes are provider-managed and are not listed.


## Five review questions

1. **Retired lab and reserved partner range:** EX07 is retained as occupied because the source notes say the office firewall continues routing it until 31 March 2027. EX06 is retained as occupied because the payments partner has reserved it for planned 2027 use. The planned EX14 range is also excluded. A retired label or a future reservation is not permission to reuse an address block.
2. **Usable addresses:** `/28` has 16 total addresses, less the provider's 5 reserved addresses = **11 usable**. `/27` has 32 total, less 5 = **27 usable**.
3. **Broad TGW route security:** Sending the whole cloud aggregate to TGW from prod route tables would permit routes to destinations outside the approved flows. It would break isolation expectations such as staging being unable to reach prod/DR and app tiers being unable to use the prod–DR data peering. The TGW forwards whatever it is given, so explicit narrow routes are required.
4. **Source of address-plan numbers:** CIDRs and route attachments are read from `network-plan.json`; peak values are from `capacity.csv`; existing ranges are from `existing-networks-normalised.csv`. The table is a human-readable rendering of those structured inputs.
5. **Validation evidence:** `VALIDATION-OUTPUT.txt` is the complete output from the last run of the validator that actually exists in the supplied kit. The official `tools/check_plan.py` was not present in the uploaded ZIP, so its advertised 38 checks remain unverified.

## Basic 9-subnet explanation

The prod environment needs three tiers in each of three zones, giving nine subnets. For each subnet, required capacity is `ceil(peak_hosts_per_zone × 1.3)`. A `/26` contains 64 addresses and has 59 usable addresses after the provider's five-address reservation; a `/22` has 1,024 total and 1,019 usable. Prod public needs 52 usable addresses, so `/26` is sufficient; prod app needs 533, so `/22` is sufficient; prod data needs 24, so `/27` is sufficient. Public subnets have an Internet Gateway route because they host internet-facing load balancers. App subnets use NAT gateways for outbound internet access, while data subnets have no default route and therefore no internet path. The three zones use separate public and app subnet blocks so that one zone can fail without forcing the other zones to share its subnet or NAT gateway.
