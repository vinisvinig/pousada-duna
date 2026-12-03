# Gera <site>/index.html autossuficiente a partir de <site>/src/index.src.html
# - fontes do Google Fonts (link stylesheet) viram @font-face base64 (só latin)
# - src="assets/..." / url(assets/...) viram data URI
# - <script type="module"> com import 'three' é empacotado com esbuild (precisa de NM=pasta com node_modules)
# Uso: python3 build.py <site> [pasta_node_modules]
import re,sys,os,base64,subprocess,urllib.request,mimetypes
site=sys.argv[1].rstrip('/'); NM=sys.argv[2] if len(sys.argv)>2 else None
D=os.path.dirname(os.path.abspath(__file__))+'/'+site
src=open(D+'/src/index.src.html').read()
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA)).read()
def fonts(m):
  css=get(m.group(1).replace('&amp;','&')).decode()
  out=''
  for blk in re.findall(r'/\* ([\w-]+) \*/\s*(@font-face\s*{[^}]*})',css):
    if blk[0]!='latin': continue
    f=blk[1]; u=re.search(r'url\((https[^)]+)\)',f).group(1)
    out+=f.replace(u,'data:font/woff2;base64,'+base64.b64encode(get(u)).decode())+'\n'
  return '<style>'+out+'</style>'
src=re.sub(r'<link rel="preconnect"[^>]*>\n?','',src)
src=re.sub(r'<link rel="stylesheet" href="(https://fonts.googleapis.com[^"]*)">',fonts,src)
def data(p):
  fp=D+'/'+p; mt=mimetypes.guess_type(fp)[0] or 'application/octet-stream'
  if fp.endswith('.webp'): mt='image/webp'
  return 'data:%s;base64,%s'%(mt,base64.b64encode(open(fp,'rb').read()).decode())
src=re.sub(r'''(["'(])(assets/[\w./-]+)(["')])''',lambda m:m.group(1)+data(m.group(2))+m.group(3),src)
m=re.search(r'<script type="module">(.*?)</script>',src,re.S)
if m and "from 'three" in m.group(1):
  tmp=NM+'/_mod.js'; open(tmp,'w').write(m.group(1).replace("from 'three/addons/","from 'three/examples/jsm/"))
  subprocess.run([NM+'/node_modules/.bin/esbuild',tmp,'--bundle','--minify','--format=iife','--outfile='+tmp+'.out','--log-level=warning'],check=True,cwd=NM)
  src=src.replace(m.group(0),'<script>'+open(tmp+'.out').read().replace('</script','<\\/script')+'</script>')
open(D+'/index.html','w').write(src)
print(site,'ok',len(src)//1024,'KB')
