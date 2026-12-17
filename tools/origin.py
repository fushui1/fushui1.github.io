"""Test first hops, encoded queries, final responses and the recorded Pages alias exception."""
import concurrent.futures, subprocess, sys
host = "fushui1.github.io"
query = "?probe=a%2Bb%20c"
routes = ["/", "/"+query, "/extension-studio/", "/extension-studio/tablattice/privacy/"+query,
          "/ios/batchpetal/ja/support/"+query, "/mac/pagequota/privacy/fr-FR/"+query,
          "/missing-product-1217/"+query, "/extension-studio/unknown-1217/"+query]
def probe(pair):
    origin, route = pair
    url = origin + route
    dest = "https://" + host + route
    missing = 'missing-' in route or 'unknown-' in route
    status = "404" if missing else "200"
    # No -k, no automatic redirect. The HTTPS requests also test the final URLs.
    for attempt in range(3):
        result = subprocess.run(["curl","-sS","--connect-timeout","6","-m","16","-o","/dev/null",
                                 "-w","%{response_code}\t%{redirect_url}",url],capture_output=True,text=True)
        if result.returncode not in (28,35,52,56) and not result.stdout.startswith("5"): break
    ok = result.stdout == ("301\t"+dest if origin.startswith("http:") else status+"\t") and not result.returncode
    verdict = ("ALIAS" if 'www.' in origin else "OK" if ok else "FAIL")
    return '\t'.join((verdict,url,result.stdout,result.stderr.strip().split('\n')[0][:140]))
origins = [s + w + host for s in ("http://","https://") for w in ("","www.")]
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    lines = list(pool.map(probe,[(o,r) for o in origins for r in routes]))
print('\n'.join(lines))
sys.exit(any(row.startswith('FAIL') for row in lines))
