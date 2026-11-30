import json, subprocess, sys
P='/root/.claude/plugins/synced/9bc4546b-4396-4e4c-8b29-c91e6b76aee3_88309b7a-cf44-4760-9a74-b35bc5ad6a15/instagram-advocacia/skills'
canal=sys.argv[2] if len(sys.argv)>2 else 'resposta'
ok=True
for r in json.load(open(sys.argv[1])):
    t=r['t']
    o=subprocess.run(['python3',f'{P}/ig-oab/oab.py','--texto',t],capture_output=True,text=True).stdout
    c=subprocess.run(['python3','/tmp/checagem/checagem.py','--canal',canal,'--texto',t],capture_output=True,text=True).stdout
    d=subprocess.run(['python3',f'{P}/ig-humanizar/detectar.py','-','--json'],input=t,capture_output=True,text=True).stdout
    vo='OK' if 'VEREDITO  OK' in o else 'VER'; vc='OK' if 'VEREDITO OK' in c else 'VER'
    try:
        j=json.loads(d); j=j[-1] if isinstance(j,list) else j; nota=j.get('geral') or j.get('nota'); vic=[x for x in j.get('checagens',[])]
    except Exception: nota='?'
    if vo!='OK' or vc!='OK':
        ok=False; print(o[-600:]); print(c[-600:])
    print(f"{r['u'][:26]:26s} {len(t):4d} oab={vo} casa={vc} humana={nota}")
print('TUDO OK' if ok else 'REVER')
