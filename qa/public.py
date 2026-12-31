"""Contrasta todo el contenido publicado contra dist, sin contactar clientes."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys, subprocess, hashlib
base=sys.argv[1].rstrip('/')
def check(f):
    path=str(f.relative_to('dist')).removesuffix('index.html')
    if path=='404.html': path='comprobacion-pagina-ausente/'
    res=subprocess.run(['curl','-sSL','--max-time','25','--retry','2','--compressed','-w','%{http_code}',base+'/'+path],capture_output=True,check=True)
    data,status=res.stdout[:-3],res.stdout[-3:]
    expected=f.read_bytes()
    # Cloudflare elimina estos dos comentarios al servir el dominio personalizado.
    if base=="https://r2reformas.es" and f.suffix==".html" and data!=expected:
        expected=expected.replace(b"<!--email_off-->",b"").replace(b"<!--/email_off-->",b"")
    valid=status==(b'404' if f.name=='404.html' else b'200') and data==expected
    print(path or '/',status.decode(),hashlib.sha256(data).hexdigest()[:10],'OK' if valid else 'DIFERENTE',flush=True)
    return valid
with ThreadPoolExecutor(5) as pool:
    results=list(pool.map(check,[f for f in Path('dist').rglob('*') if f.is_file() and not f.name.startswith('_')]))
print(sum(results),'/',len(results))
sys.exit(int(not all(results)))
