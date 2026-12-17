"""Compare the actual deployed bytes over TLS. Use an output file outside the site."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import subprocess
import sys
import time
from check import outputs, ORIGIN


def check(entry):
    route,file=entry
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    url=ORIGIN+route
    for attempt in range(4):
        if attempt:
            time.sleep(attempt*1.5)
        target=url if not attempt else url+'?revision='+digest[:12]
        r=subprocess.run(['curl','--compressed','--max-time','22','--connect-timeout','7','-sS',
                          '-w','%{http_code}',target],capture_output=True)
        status=r.stdout[-3:].decode(errors='replace')
        remote=hashlib.sha256(r.stdout[:-3]).hexdigest()
        if r.returncode==0 and status=='200' and remote==digest:
            return ['OK',url,status,digest,remote,target]
    return ['FAIL',url,status,digest,remote,target]


if __name__=='__main__':
    out=Path(sys.argv[1])
    todo=sorted(outputs())
    failed=0
    with out.open('w') as handle, ThreadPoolExecutor(7) as pool:
        for i,result in enumerate(pool.map(check,todo),1):
            if result[0]!='OK':
                print(result[:3],flush=True)
                failed+=1
            handle.write('\t'.join(result)+'\n')
            if not i%50:
                handle.flush()
                print(i,'/',len(todo),flush=True)
    print(len(todo)-failed,'matched,',failed,'failed')
    sys.exit(bool(failed))
