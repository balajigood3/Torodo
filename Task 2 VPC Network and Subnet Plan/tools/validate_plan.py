#!/usr/bin/env python3
"""Independent validation for this delivered plan; not Torodo's omitted checker."""
import csv,json,ipaddress,math,sys
p=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'network-plan.json'))
existing={r['id']:r['cidrs'].split() for r in csv.DictReader(open(sys.argv[2] if len(sys.argv)>2 else 'existing-networks-normalised.csv'))}
checks=[]
def ck(name,ok): checks.append((name,bool(ok)))
agg=ipaddress.ip_network(p['cloud_aggregate']); ck('aggregate is /14 private RFC1918',agg.prefixlen==14 and any(agg.subnet_of(x) for x in map(ipaddress.ip_network,['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'])))
ex=[ipaddress.ip_network(c) for cs in existing.values() for c in cs]; ck('aggregate avoids every normalized existing network',all(not agg.overlaps(x) for x in ex))
ck('16 existing network IDs preserved',len(existing)==16)
vs={v['name']:v for v in p['vpcs']}; ck('exactly four VPCs',len(vs)==4)
ck('VPC names and regions correct',set(vs)=={'prod','dr','staging','shared'} and vs['prod']['region']=='in-west-1' and vs['dr']['region']=='in-south-1')
for name,prefix in [('prod',16),('dr',16)]: ck(f'{name} VPC is /{prefix}',ipaddress.ip_network(vs[name]['cidr']).prefixlen==prefix)
ck('staging VPC size allowed',ipaddress.ip_network(vs['staging']['cidr']).prefixlen in (17,18))
ck('shared VPC size allowed',ipaddress.ip_network(vs['shared']['cidr']).prefixlen in (20,21,22))
ck('all VPCs inside aggregate',all(ipaddress.ip_network(v['cidr']).subnet_of(agg) for v in vs.values()))
vnets=[ipaddress.ip_network(v['cidr']) for v in vs.values()]; ck('VPCs do not overlap',all(not a.overlaps(b) for i,a in enumerate(vnets) for b in vnets[i+1:]))
subs=[]; names=[]
for v in p['vpcs']:
 for s in v['subnets']:
  n=ipaddress.ip_network(s['cidr']); subs.append((v,s,n)); names.append(s['name']); ck(f"{s['name']} proper subnet within VPC and tier",n.subnet_of(ipaddress.ip_network(v['cidr'])) and n.subnet_of(ipaddress.ip_network(v['tier_blocks'][s['tier']])))
ck('27 unique subnets',len(subs)==27 and len(set(names))==27)
ck('12 tier blocks',sum(len(v['tier_blocks']) for v in p['vpcs'])==12)
ck('subnets do not overlap',all(not a[2].overlaps(b[2]) for i,a in enumerate(subs) for b in subs[i+1:]))
for env,tier,zones,peak in [('prod','public','abc',40),('prod','app','abc',410),('prod','data','abc',18),('dr','public','ab',20),('dr','app','ab',194),('dr','data','ab',18),('staging','public','ab',8),('staging','app','ab',60),('staging','data','ab',6),('shared','public','ab',4),('shared','vpn','ab',9),('shared','tools','ab',120)]:
 for z in zones:
  s=next((s for v,s,n in subs if v['name']==env and s['tier']==tier and s['zone']==z),None)
  ck(f'{env}-{tier}-{z} meets 130% usable capacity',s is not None and ipaddress.ip_network(s['cidr']).num_addresses-5>=math.ceil(peak*1.3))
# Route lookup uses longest prefix match, with implicit local VPC route.
rt={}
for r in p['route_tables']:
 for sn in r['subnets']: rt[sn]=(r['vpc'],r['routes'])
def target(sn,dst):
 vname,routes=rt[sn]; vp=ipaddress.ip_network(vs[vname]['cidr']); ip=ipaddress.ip_network(dst).network_address
 if ip in vp:return 'local'
 matches=[(ipaddress.ip_network(x['destination']).prefixlen,x['target']) for x in routes if ip in ipaddress.ip_network(x['destination'])]
 return max(matches)[1] if matches else None
ck('every subnet has exactly one route table',len(rt)==27 and set(rt)==set(names))
ck('prod public uses IGW',all(target(f'prod-public-{z}','198.51.100.77/32')=='igw' for z in 'abc'))
ck('prod app uses same-zone NAT',all(target(f'prod-app-{z}','198.51.100.77/32')==f'nat-{z}' for z in 'abc'))
ck('prod data has no internet route',all(target(f'prod-data-{z}','198.51.100.77/32') is None for z in 'abc'))
ck('prod app office route via TGW',all(target(f'prod-app-{z}','10.0.0.1/32')=='tgw' for z in 'abc'))
ck('prod app venue route via TGW',all(target(f'prod-app-{z}','172.16.0.1/32')=='tgw' for z in 'abc'))
ck('prod payments route via private link only',all(target(f'prod-app-{z}','10.100.0.1/32')=='pcx-payments' for z in 'abc'))
ck('staging app has no private payments path',all(target(f'staging-app-{z}','10.100.0.1/32') not in ('tgw','peer-prod-dr','pcx-payments','local') for z in 'ab'))
ck('prod and DR data replication only',all(target(f'prod-data-{z}','10.41.32.1/32')=='peer-prod-dr' for z in 'abc') and all(target(f'dr-data-{z}','10.40.32.1/32')=='peer-prod-dr' for z in 'ab'))
ck('prod app cannot use peering to DR data',all(target(f'prod-app-{z}','10.41.32.1/32') not in ('peer-prod-dr','tgw','pcx-payments') for z in 'abc'))
ck('prod data cannot reach DR app',all(target(f'prod-data-{z}','10.41.16.1/32') not in ('peer-prod-dr','tgw','pcx-payments') for z in 'abc'))
ck('staging app blocked from prod and DR',all(target(f'staging-app-{z}','10.40.1.1/32') not in ('tgw','peer-prod-dr','pcx-payments') and target(f'staging-app-{z}','10.41.1.1/32') not in ('tgw','peer-prod-dr','pcx-payments') for z in 'ab'))
ck('shared tools reaches prod, DR and staging via TGW',all(target(f'shared-tools-{z}',ip+'/32')=='tgw' for z in 'ab' for ip in ['10.40.1.1','10.41.1.1','10.42.1.1']))
ck('prod and staging app reach shared tools via TGW',all(target(f'{env}-app-{z}','10.42.132.1/32')=='tgw' for env,zs in [('prod','abc'),('staging','ab')] for z in zs))
ck('DR public uses IGW and DR app same-zone NAT',all(target(f'dr-public-{z}','198.51.100.77/32')=='igw' and target(f'dr-app-{z}','198.51.100.77/32')==f'nat-{z}' for z in 'ab'))
ck('DR app office route via TGW',all(target(f'dr-app-{z}','10.0.0.1/32')=='tgw' for z in 'ab'))
ck('staging app internet uses NAT',all(target(f'staging-app-{z}','198.51.100.77/32')=='nat-a' for z in 'ab'))
ck('staging data has no internet route',all(target(f'staging-data-{z}','198.51.100.77/32') is None for z in 'ab'))
ck('prod data staff VPN route via TGW',all(target(f'prod-data-{z}','10.8.0.1/32')=='tgw' for z in 'abc'))
ck('shared VPN Pune route via TGW',all(target(f'shared-vpn-{z}','10.32.0.1/32')=='tgw' for z in 'ab'))
ck('shared tools internet via NAT',all(target(f'shared-tools-{z}','198.51.100.77/32')=='nat-a' for z in 'ab'))
ck('shared public internet via IGW',all(target(f'shared-public-{z}','198.51.100.77/32')=='igw' for z in 'ab'))
for name,ok in checks: print(('PASS' if ok else 'FAIL')+' '+name)
print(f'{sum(x for _,x in checks)} PASS, {sum(not x for _,x in checks)} FAIL')
sys.exit(0 if all(x for _,x in checks) else 1)
