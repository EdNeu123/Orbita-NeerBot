import os,re,time,json,socket,secrets,subprocess,shutil,threading,urllib.request,webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import psutil
from comunidade import Community, write, verify, card
home=Path(__file__).resolve().parent
import ipaddress, interacoes
from instalacao import find_root
root=find_root()
saved=root/'Astro/Saved'
ini=saved/'Config/WindowsServer/AstroServerSettings.ini'
world=saved/'SaveGames'
vault=home/'Copias'
test_lock=threading.Lock()
prefs=home/'preferencias.json'
opt=json.loads(prefs.read_text()) if prefs.exists() else {}
for key in ('hook','protectedHook','verified','quarter'):opt.pop(key,None)
community=Community(home)
if not opt.get('channel') and community.data.get('board'):
    found=re.fullmatch(r'https://discord.com/channels/([0-9]+)/([0-9]+)/[0-9]+',community.data['board'])
    if found and found[1]==opt.get('guild'):opt['channel']=found[2]
def persist(settings):
    write(prefs,settings)
    opt.update(settings)
url='http://127.0.0.1:8788'
lock=threading.RLock()
events=[]
last=0
tracked=None
wanted=False
attempts=[]
def note(msg):
    events.insert(0,time.strftime('%H:%M  ')+msg)
    del events[8:]
    settings=opt.copy()
    if settings.get('bot') and settings.get('channel') and settings.get('logs',True):
        def post():
            try:
                card(settings,'📡  Diário de bordo',msg,footer=get('ServerName') or 'Astroneer')
                events.insert(0,'Discord confirmou a entrega.')
            except ValueError as e:events.insert(0,str(e))
            del events[8:]
        threading.Thread(target=post,daemon=True).start()
def instances():
    for p in psutil.process_iter(['name','exe']):
        if (p.info['name'] or '').lower().startswith('astroserver') and Path(p.info['exe'] or '').is_relative_to(root) and 'Shipping' in p.name():yield p
def proc():
    procs=list(instances())
    if len(procs)>1:
        return next((p for p in procs if any(c.laddr.port==8777 for c in p.net_connections('udp'))),None)
    return procs[0] if procs else None
def active():
    return any((p.info['name'] or '').lower().startswith('astroserver') and Path(p.info['exe'] or '').is_relative_to(root) for p in psutil.process_iter(['name','exe']))
def read():
    return ini.read_text(encoding='utf-8-sig')
def get(k):
    return dict(re.findall(r'^(\w+)=(.*)$',read(),re.M)).get(k,'')
def check(ok,msg):
    if not ok:raise ValueError(msg)
def slots():
    data=ini.with_name('GameUserSettings.ini').read_text(encoding='utf-8-sig')
    m=re.search(r'(?m)^MaxPlayers=([0-9]+)$',data)
    return int(m[1]) if m else 8
def configure(d):
    check(not active(),'Feche o servidor pela Steam antes de salvar.')
    check('[/Script/Astro.AstroServerSettings]' in read(),'Arquivo do servidor incompleto.')
    pw=d['pw']
    check(isinstance(pw,str) and not any(x in pw for x in '\n\r\0'),'Use uma senha de uma linha.')
    limit=str(d.get('limit',slots()))
    check(limit in '1 2 3 4 5 6 7 8'.split(),'Escolha de 1 a 8 jogadores.')
    game=ini.with_name('GameUserSettings.ini')
    data=game.read_text(encoding='utf-8-sig')
    changed,n=re.subn(r'(?m)^MaxPlayers=\d+$','MaxPlayers='+limit,data)
    if not n and '[/Script/Astro.AstroGameUserSettings]' in data:
        changed=data.replace('[/Script/Astro.AstroGameUserSettings]','[/Script/Astro.AstroGameUserSettings]\nMaxPlayers='+limit,1)
    else:check(n==1,'Confira MaxPlayers em GameUserSettings.ini.')
    name=d['name'].strip()
    check(re.fullmatch(r'[\w .-]{1,40}',name),'Confira o nome do servidor.')
    address=d.get('ip',get('PublicIP')).strip()
    try:address=str(ipaddress.IPv4Address(address))
    except ValueError:raise ValueError('Informe o IPv4 do servidor, sem porta.')
    engine=ini.with_name('Engine.ini')
    text=engine.read_text(encoding='utf-8-sig') if engine.exists() else ''
    if re.search(r'(?im)^Port=.*$',text):
        check(re.search(r'(?im)^Port=8777$',text),'O painel usa a porta 8777. Confira Engine.ini.')
    elif '[URL]' in text:text=text.replace('[URL]','[URL]\nPort=8777',1)
    else:text+='\n[URL]\nPort=8777\n'
    if not engine.exists() or text!=engine.read_text(encoding='utf-8-sig'):
        if engine.exists():shutil.copy2(engine,engine.with_suffix('.'+str(time.time_ns())+'.bak'))
        engine.write_text(text,encoding='utf-8')
    vals=dict(PublicIP=address,ServerName=name,ConsolePort='28777',ConsolePassword=get('ConsolePassword') or secrets.token_hex(24),AutoSaveGameInterval='300',BackupSaveGamesInterval='1800')
    if 'MaximumPlayerCount=' in read():vals['MaximumPlayerCount']=limit
    if d.get('remove'):vals['ServerPassword']=''
    elif pw:vals['ServerPassword']=pw
    s=read()
    for k,v in vals.items():
        pat='(?m)^'+k+'=.*$'
        if re.search(pat,s):s=re.sub(pat,lambda _:k+'='+v,s)
        else:s=s.replace('[/Script/Astro.AstroServerSettings]','[/Script/Astro.AstroServerSettings]\n'+k+'='+v,1)
    shutil.copy2(ini,ini.with_suffix('.'+str(time.time_ns())+'.bak'))
    tmp=ini.with_suffix('.tmp')
    tmp.write_text(s,encoding='utf-8')
    if data!=changed:
        shutil.copy2(game,game.with_suffix('.'+str(time.time_ns())+'.bak'))
        stage=game.with_suffix('.tmp')
        stage.write_text(changed,encoding='utf-8')
        stage.replace(game)
    tmp.replace(ini)
def rcon(cmd='DSListPlayers'):
    check(len(list(instances()))==1,'O console exige uma única instância do servidor.')
    check(get('ConsolePort')=='28777' and get('ConsolePassword'),'Console indisponível. Configure com o servidor parado.')
    p=proc()
    check(p and any(c.laddr.port==28777 and c.status=='LISTEN' for c in p.net_connections('tcp')),'Console ainda indisponível.')
    with socket.create_connection(('127.0.0.1',28777),2) as c:
        c.sendall((get('ConsolePassword')+'\n').encode())
        time.sleep(.12)
        c.sendall((cmd+'\n').encode())
        if cmd in ('DSSaveGame','DSServerShutdown'):
            time.sleep(1)
            return
        buf=b''
        while len(buf)<1000000:
            part=c.recv(65536)
            if not part:break
            buf+=part
            try:return json.loads(buf.strip(b'\x00\r\n '))
            except ValueError:pass
        raise ValueError('Console sem resposta.')
def players():
    return [x for x in rcon()['playerInfo'] if x.get('inGame')]
def copies():
    return sorted([f.name for f in vault.glob('20*') if (f/'SaveGames').is_dir()],reverse=True)
def backup():
    global last
    check(any(world.rglob('*.savegame')),'Ainda não há mundo salvo.')
    path=vault/time.strftime('%Y-%m-%d %H-%M-%S')
    temp=vault/secrets.token_hex(8)
    before={f:f.stat().st_mtime_ns for f in world.rglob('*') if f.is_file()}
    shutil.copytree(world,temp/'SaveGames')
    check(before=={f:f.stat().st_mtime_ns for f in world.rglob('*') if f.is_file()},'O mundo mudou durante a cópia. Tente novamente.')
    temp.rename(path)
    last=time.time()
def start():
    global wanted
    check(not active(),'Servidor já iniciado.')
    check(get('PublicIP'),'Salve o IPv4 em Configurações primeiro.')
    subprocess.Popen([str(root/'AstroServer.exe')],cwd=root,creationflags=subprocess.CREATE_NO_WINDOW)
    wanted=True
def vpn_address():
    try:
        interfaces=psutil.net_if_stats()
        for name,addresses in psutil.net_if_addrs().items():
            if 'radmin' in name.lower() and interfaces.get(name) and interfaces[name].isup:
                for item in addresses:
                    if item.family==socket.AF_INET and not ipaddress.IPv4Address(item.address).is_link_local:
                        return item.address
    except (OSError,psutil.Error,ValueError):
        pass
    return ''

def test_copy(name):
    import hashlib,tempfile
    check(isinstance(name,str) and re.fullmatch(r'20\d\d-\d\d-\d\d \d\d-\d\d-\d\d',name) and name in copies(),'Escolha uma cópia válida.')
    source=vault/name/'SaveGames'
    def verify_path(path):
        info=path.lstat()
        check(not path.is_symlink() and not getattr(info,'st_file_attributes',0)&1024,'A cópia contém um link.')
    verify_path(vault/name)
    verify_path(source)
    def hashes(folder):
        result={}
        for file in folder.rglob('*'):
            verify_path(file)
            if file.is_dir():continue
            check(file.is_file(),'Arquivo inválido.')
            with file.open('rb') as stream:
                result[file.relative_to(folder)]=(file.stat().st_size,hashlib.file_digest(stream,'sha256').digest())
        return result
    expected=hashes(source)
    worlds=[size for path,(size,_) in expected.items() if path.suffix.lower()=='.savegame']
    check(worlds and all(worlds),'Cópia sem mundo ou com arquivo vazio.')
    with tempfile.TemporaryDirectory(dir=home,prefix='teste-') as temp:
        staged=shutil.copytree(source,Path(temp)/'SaveGames')
        check(expected==hashes(staged),'Os arquivos da restauração de teste divergem.')
    size=sum(size for size,_ in expected.values())/1048576
    return f'{name} · {len(expected)} arquivo(s) · {size:.2f} MiB · SHA-256 idêntico na restauração temporária.'

def action(d):
    global wanted
    a=d['a']
    if a=='config':configure(d);return 'Configuração salva. Clique em Iniciar.'
    if a=='prefs':
        persist(community.configure(d,opt))
        return 'Preferências salvas.'
    if a=='link':return community.link(d)
    if a in ('verify','testbot','botplayers','boardnow'):
        if a=='verify' or not opt.get('identity'):persist(dict(opt,**verify(opt)))
        if a=='verify':return 'NeerBot verificado em #'+opt['channelName']
        check(opt.get('bot'),'Salve o token do bot primeiro.')
        if a=='testbot':
            card(opt,'🐾  NeerBot na escuta!','Comunicação com a base confirmada. Capacete pronto, oxigênio cheio e patinhas nos controles.')
            return 'Mensagem enviada pelo NeerBot.'
        online=players() if active() else []
        server=get('ServerName') or 'Astroneer'
        if a=='boardnow':
            community.sample(online,active(),time.time())
            community.update_board(opt,server,slots(),time.time(),force=True)
            return 'Placar atualizado pelo NeerBot.'
        text='\n'.join('🟢  '+x['playerName'] for x in online) or 'A base está vazia. Quem vai pousar primeiro?'
        card(opt,f'🧑‍🚀  Tripulação  •  {len(online)}/{slots()} online',text,footer=server)
        return 'Lista enviada pelo NeerBot.'
    if a=='register':
        check(opt.get('bot') and opt.get('interactive'),'Ative e salve as interações primeiro.')
        interacoes.register(opt)
        return 'Comando /neerbot registrado nesta comunidade.'
    if a=='start':start();return 'Inicialização solicitada.'
    if a=='backup':backup();return 'Cópia criada.'
    if a=='restore':
        n=d['copy']
        check(not active() and n in copies(),'Pare o servidor e escolha uma cópia.')
        if world.exists():world.rename(saved/('Anterior-'+str(time.time_ns())))
        try:shutil.copytree(vault/n/'SaveGames',world)
        except Exception:raise ValueError('Falha ao restaurar. Confira a pasta Saved antes de iniciar.')
        return 'Mundos restaurados. Versão anterior preservada em Saved.'
    if a=='role':
        x=next(x for x in players() if x['playerGuid']==d['id'])
        name=x['playerName']
        check(re.fullmatch(r'[\w .-]+',name) and x['playerCategory']!='Owner','Nome incompatível ou proprietário.')
        role='Whitelisted' if x['playerCategory']=='Admin' else 'Admin'
        rcon(f'DSSetPlayerCategoryForPlayerName "{name}" {role}')
        return 'Alteração solicitada. Confira a lista.'
    if a in ('stop','restart'):
        rcon('DSSaveGame')
        time.sleep(4)
        rcon('DSServerShutdown')
        wanted=False
        if a=='restart':
            for i in range(45):
                if not active():start();return 'Reinício solicitado.'
                time.sleep(1)
            raise ValueError('Ainda encerrando. Inicie manualmente depois.')
        return 'Encerramento solicitado.'
    raise ValueError('Ação desconhecida.')
def watch():
    global tracked,wanted,last
    while True:
        time.sleep(5)
        try:
            with lock:
                p=proc()
                if p:
                    if not tracked:note('Processo do servidor ativo.');wanted=True
                    tracked=p.pid
                    if time.time()-last>1800 and any(world.rglob('*.savegame')):
                        last=time.time();backup();note('Cópia automática criada.')
                elif tracked and not active():
                    tracked=None
                    note('Servidor encerrado.')
                    if wanted and opt.get('auto') and sum(t>time.time()-600 for t in attempts)<3:
                        attempts.append(time.time());start();note('Recuperação iniciada.')
        except Exception:note('Falha no monitoramento. Verifique o servidor.');time.sleep(60)
def presence():
    while True:
        try:
            with lock:
                running=active()
                try:rows=players() if running else []
                except Exception:rows=None
                now=time.time()
                changes=community.sample(rows,running,now)
                for change in changes:events.insert(0,time.strftime('%H:%M  ')+change)
                del events[12:]
                if opt.get('bot') and not opt.get('identity'):persist(dict(opt,**verify(opt)))
                community.deliver(opt,get('ServerName') or 'Astroneer',slots(),changes,now)
        except Exception as e:
            community.error=str(e) if type(e)==ValueError and len(str(e))<100 else 'Falha na sincronização da tripulação.'
            community.until=time.time()+60
        time.sleep(12)
def status():
    p=proc()
    users=None
    if p:
        try:users=players()
        except Exception:pass
    return dict(radmin=vpn_address(),duplicate=len(list(instances()))>1,on=active(),udp=bool(p and any(c.laddr.port==8777 for c in p.net_connections('udp'))),ram=round(p.memory_info().rss/1048576) if p else 0,cpu=round(p.cpu_percent(.15)/psutil.cpu_count(),1) if p else 0,users=users,events=events,name=get('ServerName'),limit=slots(),pw=bool(get('ServerPassword')),ip=get('PublicIP'),auto=opt.get('auto',False),copies=copies(),save=get('AutoSaveGameInterval'))
class Handler(BaseHTTPRequestHandler):
    def log_request(self,code='-',size='-'):
        if self.path=='/status' and code==200:return
        super().log_request(code,size)

    def send(self,data,html=False):
        try:self.respond(data,html)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):
            self.close_connection=True

    def respond(self,data,html=False):
        b=data if html else json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Type',('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers();self.wfile.write(b)
    def tutorial(self):
        path=home/'tutorial.mp4'
        if not path.is_file():return self.send_error(404)
        with path.open('rb') as stream:
            size=os.fstat(stream.fileno()).st_size
            start,end=0,size-1
            header=self.headers.get('Range')
            if header:
                match=re.fullmatch(r'bytes=([0-9]{0,18})-([0-9]{0,18})',header)
                if match:
                    left,right=match.groups()
                    start=int(left) if left else max(0,size-int(right or 0))
                    if left and right:end=min(end,int(right))
                if not match or start>end:
                    self.send_response(416)
                    self.send_header('Content-Range',f'bytes */{size}')
                    self.end_headers()
                    return
            self.send_response(206 if header else 200)
            if header:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
            self.send_header('Content-Type','video/mp4')
            self.send_header('Accept-Ranges','bytes')
            remaining=end-start+1
            self.send_header('Content-Length',str(remaining))
            self.end_headers()
            stream.seek(start)
            while remaining:
                chunk=stream.read(min(remaining,65536))
                if not chunk:break
                self.wfile.write(chunk)
                remaining-=len(chunk)

    def do_GET(self):
        if self.path=='/tutorial.mp4' and self.headers.get('Host')==url[7:]:
            try:self.tutorial()
            except ConnectionError:pass
            return
        if self.path=='/favicon.ico':
            self.send_response(204);self.end_headers();return
        if self.headers.get('Host')==url[7:] and self.path in ('/NeerBot.png','/Faixa.png','/docs/pix-20.png','/docs/pix-50.png','/docs/pix-100.png'):
            try:
                data=(home/self.path[1:]).read_bytes()
                self.send_response(200)
                self.send_header('Content-Type','image/png')
                self.send_header('Content-Length',str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except ConnectionError:pass
            return
        if self.headers.get('Host')!=url[7:] or self.path not in ('/','/index.html','/status'):return self.send_error(404)
        if self.path=='/status':
            with lock:result=dict(status(),community=community.view(opt))
            self.send(result)
        else:self.send((home/'index.html').read_bytes(),True)
    def do_POST(self):
        d=None
        if self.headers.get('Host')!=url[7:] or self.headers.get('Origin')!=url or self.headers.get('Content-Type')!='application/json' or self.path!='/action':return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            check(0<size<4096,'Dados inválidos.')
            d=json.loads(self.rfile.read(size))
            if d['a']=='testcopy':
                check(test_lock.acquire(False),'Já existe um teste em andamento.')
                try:msg=test_copy(d.get('copy'))
                finally:test_lock.release()
                return self.send(dict(msg=msg))
            with lock:
                msg=action(d)
                if d['a'] not in ('register','boardnow','verify','link','prefs','testbot','botplayers'):note(msg)
                else:events.insert(0,time.strftime('%H:%M  ')+msg)
            self.send(dict(msg=msg))
        except ValueError as e:
            if isinstance(d,dict) and d.get('a') in ('testbot','botplayers'):
                print('NeerBot:',str(e),flush=True)
            self.send(dict(error=str(e)))
        except Exception:self.send(dict(error='Operação não concluída. Confira o processo, os arquivos e o console.'))
if __name__=='__main__':
    if not (root/'AstroServer.exe').is_file() or not ini.exists() or not ini.with_name('GameUserSettings.ini').exists():
        print('Instale e execute ASTRONEER Dedicated Server uma vez pela Steam. Veja o guia.')
        webbrowser.open((home/'index.html').as_uri())
        raise SystemExit(1)
    print(url)
    server=ThreadingHTTPServer(('127.0.0.1',8788),Handler)
    if opt.get('bot') and opt.get('channel') and not opt.get('identity'):
        try:persist(dict(opt,**verify(opt)))
        except ValueError as e:print('NeerBot:',e,flush=True)
    threading.Timer(1,webbrowser.open,args=(url,)).start()
    threading.Thread(target=watch,daemon=True).start()
    threading.Thread(target=interacoes.run,args=(opt,community,slots,lock),daemon=True).start()
    threading.Thread(target=presence,daemon=True).start()
    server.serve_forever()
