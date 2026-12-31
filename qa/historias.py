"""Prueba de integración editorial aislada. Emplea solo rectángulos planos en una carpeta temporal."""
from pathlib import Path
import tempfile, shutil, json, subprocess, sys
from PIL import Image
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    for n in ('build.py','revista.py','editorial.py','config.json','servicios.json','comparador.css','comparador.js'):
        shutil.copy(n,t/n)
    (t/'obras').mkdir()
    (t/'assets/obras').mkdir(parents=True)
    for nombre in ('main.css','menu.js','galeria.js','consulta.js'):
        shutil.copy(Path('assets')/nombre,t/'assets'/nombre)
    for j in range(3):
        case=json.loads(Path('plantilla.json').read_text())
        for k in ['titulo','pregunta','detalle','punto_de_partida','decision','resultado','consulta_whatsapp','servicio']:
            case[k]='PRUEBA '+str(j)
        case.update(real=True,aprobada=j!=0,permiso_publicacion=True,comparables=j==1,ruta_servicio='/reforma-de-banos/')
        for i,p in enumerate(case['fotos']):
            src='/assets/obras/%s-%s.webp'%(j,i)
            Image.new('RGB',(800,480),['green','gray','blue','red'][i]).save(t/src[1:])
            p.update(real=True,permiso=True,privacidad_revisada=True,alt='Prueba',pie='Prueba',autoria='Prueba',ancho=800,alto=480,src=src)
        (t/f'obras/prueba-{j}.json').write_text(json.dumps(case))
        subprocess.run([sys.executable,str(t/'build.py')],check=True)
        index=t/'dist/reportajes/index.html'
        assert (index.exists()==(j>0)) and not (t/'dist/assets/obras/0-0.webp').exists()
        if j:
            page=(t/f'dist/reportajes/prueba-{j}/index.html').read_text()
            assert ('data-r2-comparador' in page)==(j==1)
            assert index.read_text().count('href="/reportajes/prueba-')==j
            assert len(list((t/'dist/assets/obras').glob('*.webp')))==j*4
            assert 'PRUEBA 0' not in index.read_text()
    for f in (t/'obras').glob('*.json'):
        case=json.loads(f.read_text())
        case['aprobada']=False
        f.write_text(json.dumps(case))
    subprocess.run([sys.executable,str(t/'build.py')],check=True)
    assert not (t/'dist/reportajes').exists() and not (t/'dist/assets/obras').exists()
    cfg=json.loads((t/'config.json').read_text())
    cfg['simulaciones']=False
    (t/'config.json').write_text(json.dumps(cfg))
    subprocess.run([sys.executable,str(t/'build.py')],check=True)
    assert not (t/'dist/revista').exists()
    assert '/revista/' not in (t/'dist/index.html').read_text()
print('Correcto. Cero, uno, varios, retirada, secuencia y comparador.')
