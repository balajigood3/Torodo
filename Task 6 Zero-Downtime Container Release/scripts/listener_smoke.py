import json, time, urllib.request, urllib.error
URL="http://127.0.0.1:8080"
ok=failed=wrong=0
end=time.time()+10
while time.time()<end:
 try:
  req=urllib.request.Request(URL+"/items",data=json.dumps({"title":"smoke","dur":"12:30"}).encode(),headers={"Content-Type":"application/json"})
  with urllib.request.urlopen(req,timeout=2) as r:
   body=json.loads(r.read()); ok += (r.status==201 and "id" in body)
 except Exception: failed+=1
 time.sleep(.05)
print(json.dumps({"successful_writes":ok,"failed":failed,"wrong":wrong,"duration_seconds":10}))
