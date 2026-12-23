"""Prepara evidências por versão. Não julga qualidade criativa."""
import argparse, hashlib, json, os, shutil, subprocess
from pathlib import Path
from fractions import Fraction
p=argparse.ArgumentParser()
p.add_argument('video', type=Path)
p.add_argument('--segundos', type=float, required=True)
p.add_argument('--sem-fala', action='store_true')
p.add_argument('--sem-audio', action='store_true')
a=p.parse_args()
os.environ['PYTHONUTF8']='1'
os.environ['PATH']+=os.pathsep+str(Path.home()/'.watch-skill'/'bin')
f=a.video.resolve(strict=True)
def call(*cmd):
    return subprocess.run([str(x) for x in cmd],capture_output=True,encoding='utf8',errors='replace')
def check(*cmd):
    r=call(*cmd)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    return r.stdout
with f.open('rb') as stream: sha=hashlib.file_digest(stream,'sha256').hexdigest()
out=f.parent/(f.stem+'-qa-'+sha[:10])
out.mkdir(exist_ok=True)
def write(file,data): (out/file).write_text(data,encoding='utf8')
info=json.loads(check('ffprobe','-v','error','-show_streams','-show_format','-of','json',f))
v=next(x for x in info['streams'] if x['codec_type']=='video')
aud=any(x['codec_type']=='audio' for x in info['streams'])
duration=float(v.get('duration') or info['format']['duration'])
fps=float(Fraction(v['avg_frame_rate']))
errors=[]
if any(abs(t-a.segundos)>1/fps+.001 for t in (duration,float(info['format']['duration']))): errors.append('duração')
if not aud and not a.sem_audio: errors.append('sem áudio')
write('probe.json',json.dumps(info,indent=2))
filters=['-af','silencedetect=n=-45dB:d=0.35,ebur128=peak=true:framelog=verbose'] if aud else []
r=call('ffmpeg','-hide_banner','-nostats','-xerror','-i',f,'-vf','blackdetect=d=0.015:pix_th=0.04,freezedetect=n=-55dB:d=0.6',*filters,'-f','null','-')
write('decodificacao.txt',r.stderr)
if r.returncode: errors.append('erro ao decodificar')
for name,opts in [('inicio',['-frames:v','1']),('final',['-update','1']),('grade-%02d',['-vf','fps=5,scale=216:-2,tile=5x4:padding=2','-q:v','2'])]:
    seek=['-sseof','-0.2'] if name=='final' else []
    check('ffmpeg','-loglevel','error','-y',*seek,'-i',f,*opts,out/(name+'.jpg'))
if aud: check('ffmpeg','-loglevel','error','-y','-i',f,'-vn','-ac','1','-ar','24000',out/'escuta.wav')
if not (out/'watch.txt').exists():
    if shutil.which('watch-skill'):
        dr=call('watch-skill','doctor','--json')
        write('doctor.json',dr.stdout)
        if not dr.returncode:
            r=call('watch-skill','watch',f,'--resolution','432','--max-frames','60','--timestamps','0,'+str(max(0,duration-1/fps)), '--out-dir',out/'watch',*(['--no-whisper'] if a.sem_fala or not aud else ['--word-timestamps']))
            ok=not r.returncode and 'Indexed:' in r.stdout and 'frame_' in r.stdout
            write('watch.txt' if ok else 'watch-erro.txt',r.stdout+'\n'+r.stderr)
if not (out/'watch.txt').exists():errors.append('Watch incompleto, conferir e usar MCP ou corrigir ambiente')
report=dict(arquivo=f.name,sha256=sha,segundos=duration,fps=fps,largura=v['width'],altura=v['height'],audio=aud,alertas=errors,estado='Falta julgamento audiovisual',pasta=str(out))
write('estado.json',json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps(report,ensure_ascii=False))
raise SystemExit(1 if errors else 0)
