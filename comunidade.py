"""Presença, integrações e tempo observado pelo painel Órbita."""
import base64, ctypes, json, re, time, urllib.error, urllib.request, secrets
from pathlib import Path

class Blob(ctypes.Structure):
    _fields_=[('size',ctypes.c_uint32),('ptr',ctypes.c_void_p)]

def secret(value, decode=False):
    if not value: return ''
    raw=base64.b64decode(value) if decode else value.encode()
    buf=ctypes.create_string_buffer(raw)
    src=Blob(len(raw),ctypes.addressof(buf))
    out=Blob()
    lib=ctypes.windll.crypt32
    fn=lib.CryptUnprotectData if decode else lib.CryptProtectData
    if not fn(ctypes.byref(src),None,None,None,None,1,ctypes.byref(out)):
        raise ValueError('Não foi possível acessar o cofre do Windows.')
    try:
        b=ctypes.string_at(out.ptr,out.size)
        return b.decode() if decode else base64.b64encode(b).decode()
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(out.ptr))

def write(file,data):
    temp=file.with_suffix('.tmp')
    temp.write_text(json.dumps(data),encoding='utf8')
    temp.replace(file)

def request(url,method='GET',payload=None,token=None,gif=None):
    headers={'User-Agent':'DiscordBot (https://discord.com, 1.0)','Content-Type':'application/json'}
    if token: headers['Authorization']='Bot '+token
    body=json.dumps(payload).encode() if payload else None
    if gif:
        boundary=secrets.token_hex(20)
        headers['Content-Type']='multipart/form-data; boundary='+boundary
        body=(f'--{boundary}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'.encode()
              +body+f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="files[0]"; filename="{gif.name}"\r\nContent-Type: image/gif\r\n\r\n'.encode()
              +gif.read_bytes()+f'\r\n--{boundary}--\r\n'.encode())
    req=urllib.request.Request(url,body,headers,method=method)
    try:
        with urllib.request.urlopen(req,timeout=7) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        raise ValueError({401:'Token inválido',403:'Confira permissões e hierarquia do cargo',404:'Confira canal, membro e IDs',429:'Limite de envios do Discord'}.get(e.code,'Erro no Discord')+f' ({e.code})') from None
    except (OSError,ValueError):
        raise ValueError('Discord indisponível.') from None

def snow(value):
    if not re.fullmatch('[0-9]{15,21}',value):raise ValueError('Informe o ID numérico do Discord.')
    return value

def duration(sec):
    return f'{int(sec//3600)}h {int(sec%3600//60):02d}min'

API='https://discord.com/api/v10'
def destination(opt):
    return API+'/channels/'+snow(opt.get('channel',''))+'/messages'

def verify(opt):
    if not opt.get('bot'):raise ValueError('Salve o token do NeerBot.')
    token=secret(opt['bot'],True)
    me=request(API+'/users/@me',token=token)
    channel=request(destination(opt).removesuffix('/messages'),token=token)
    if not me.get('bot') or channel.get('guild_id')!=snow(opt.get('guild','')):
        raise ValueError('Confira o bot e o servidor do canal.')
    return dict(identity=snow(me['id']),nickname=me['username'],channelName=channel['name'],
                avatar=me.get('avatar') or '',checked=int(time.time()))

def send_bot(opt,payload,gif=None,mid=None):
    url=destination(opt)
    if mid:url+='/'+snow(mid)
    payload['allowed_mentions']={'parse':[]}
    result=request(url,'PATCH' if mid else 'POST',payload,token=secret(opt['bot'],True),gif=gif)
    if result.get('webhook_id') or result.get('author',{}).get('id')!=snow(opt.get('identity','')):
        raise ValueError('Autoria do NeerBot não confirmada.')
    return result

def card(opt,title,body,color=0x51e2cb,footer='Órbita   •   ASTRONEER'):
    return send_bot(opt,dict(embeds=[dict(title=title,description=body[:3900],color=color,
        footer=dict(text=footer),timestamp=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))]))

class Community:
    def __init__(self,home):
        self.file=home/'tripulacao.json'
        self.data=json.loads(self.file.read_text()) if self.file.exists() else {}
        self.roster=self.data.setdefault('roster',{})
        self.online=None
        self.last=0
        self.next=0
        self.error=''
        self.session={}
        self.live=False
        self.until=0
        self.pin_error=''
        self.arrivals=[]
        self.departures=[]

    def sample(self,rows,running,now):
        self.live=running
        if rows is None:
            self.last=0
            return []
        current={str(p['playerGuid']):p['playerName'] for p in rows if p.get('playerGuid') and str(p['playerGuid'])!='0'}
        prev=self.online or {}
        delta=now-self.last if self.last and 0<now-self.last<=35 else 0
        for guid,name in current.items():
            item=self.roster.setdefault(guid,dict(seconds=0))
            item.update(name=name,last=int(now))
            if guid in prev:
                item['seconds']+=delta
                self.session[guid]=self.session.get(guid,0)+delta
            else:self.session[guid]=0
        changes=[]
        self.arrivals=[]
        self.departures=[]
        if self.online is not None and running:
            self.arrivals=[current[k] for k in current if k not in prev]
            self.departures=[(prev[k],duration(self.session.get(k,0))) for k in prev if k not in current]
            changes=[n+' entrou' for n in self.arrivals]
            changes+=[n+' saiu · '+elapsed for n,elapsed in self.departures]
        self.online=current
        self.last=now
        if current or changes:write(self.file,self.data)
        return changes

    def view(self,opt):
        keys=['milestones','interactive','channel','channelName','checked','nickname','identity','label','guild','role','live','logs','joins','ranking','grant','hours']
        options={k:opt.get(k) for k in keys}
        options.update(gateway=getattr(self,'gateway','Desativado'),memes=opt.get('memes',True),pin=opt.get('pin',False),
                       pinned=self.data.get('pinned'),board=self.data.get('board',''),
                       pinError=self.pin_error)
        options.update(bot=bool(opt.get('bot')),error=self.error,updated=self.data.get('updated'),mode='bot')
        people=[dict(id=k,name=v['name'],seconds=int(v['seconds']),member=v.get('member',''),
                     online=bool(self.last and k in (self.online or {})),last=v['last'],
                     awarded=self.reward(v,opt) in v.get('awards',[]) if v.get('member') else False)
                for k,v in self.roster.items()]
        return dict(options=options,people=sorted(people,key=lambda x:-x['seconds']))

    def reward(self,v,opt):
        return '/'.join([opt.get('guild',''),opt.get('role',''),v.get('member','')])

    def link(self,d):
        v=self.roster.get(d['id'])
        if not v:raise ValueError('Jogador desconhecido.')
        member=d['member'].strip()
        if member:
            snow(member)
            if any(x is not v and x.get('member')==member for x in self.roster.values()):
                raise ValueError('Esse membro já está vinculado.')
        v['member']=member
        write(self.file,self.data)
        self.next=0
        return 'Vínculo salvo.' if member else 'Vínculo removido. Cargos existentes foram mantidos.'

    def configure(self,d,opt):
        new=opt.copy()
        if 'channel' not in d:raise ValueError('Atualize a página com Ctrl+F5.')
        new.update(channel=d['channel'].strip(),auto=bool(d['auto']),label=d.get('label','').strip()[:80])
        new['pin']=bool(d.get('pin',False))
        for key in ('memes',):
            new[key]=bool(d.get(key,opt.get(key,True)))
        for key in ['logs','live','joins','ranking','grant','milestones','interactive']:
            new[key]=bool(d.get(key,key=='logs'))
        new['hours']=int(d.get('hours') or 50)
        if not 1<=new['hours']<=100000:raise ValueError('Confira a meta de horas.')
        for key in ['guild','role']:
            value=d.get(key,'').strip()
            new[key]=snow(value) if value else ''
        if d.get('forget'):new['bot']=''
        elif d.get('token','').strip():new['bot']=secret(d['token'].strip())
        if new['grant'] and not all(new.get(k) for k in ['bot','guild','role']):
            raise ValueError('Configure bot, servidor e cargo para ativar recompensas.')
        if new.get('bot'):
            new.update(verify(new))
        else:
            new.update(identity='',nickname='',channelName='',checked=None,avatar='')
        self.next=0
        return new

    def notification(self,opt,name,limit,now,title,text,color,gif=None):
        embed=dict(title=title,description=text,color=color,
                   footer=dict(text=f'{name}  •  {len(self.online)}/{limit} online'),
                   timestamp=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(now)))
        data=dict(embeds=[embed],allowed_mentions={'parse':[]})
        if gif:
            path=Path(__file__).parent/'memes'/gif
            if path.is_file():
                embed['image']={'url':'attachment://'+gif}
                data['attachments']=[dict(id=0,filename=gif)]
                try:
                    return send_bot(opt,data,gif=path)
                except ValueError as exc:
                    if not any(code in str(exc) for code in ('(400)','(403)','(413)')):raise
                    del embed['image'],data['attachments']
        return send_bot(opt,data)

    def board_author(self,opt,now):
        author={'name':'CENTRAL DE MISSÃO   /   ASTRONEER'}
        if opt.get('avatar'):
            author['icon_url']=f"https://cdn.discordapp.com/avatars/{snow(opt['identity'])}/{opt['avatar']}.png?size=128"
        return author

    def scoreboard(self,opt,name,limit,now):
        def nick(value):
            return ' '.join(value.replace(chr(96),'′').split())[:32] or 'Astronauta'
        count=len(self.online)
        free=max(0,limit-count)
        room='Lotado' if not free else '1 vaga livre' if free==1 else f'{free} vagas livres'
        status=f'**{count}/{limit} online**   •   {room}' if self.live else '**Servidor desligado**'
        fields=[]
        shown=set()
        if opt.get('ranking') and self.roster:
            top=sorted(self.roster.items(),key=lambda item:(-item[1]['seconds'],item[1]['name'].casefold()))[:5]
            rows=[]
            for i,(guid,player) in enumerate(top,1):
                shown.add(guid)
                mark='🟢' if guid in self.online else '⚫'
                secs=int(player['seconds'])
                elapsed=f'{secs//3600}h {secs%3600//60:02d}min' if secs>=3600 else f'{secs//60} min' if secs>=60 else '<1 min'
                rows.append(f"{mark}  `{i:02}  {nick(player['name']):<16} {elapsed:>9}`")
            fields.append(dict(name='🏆  Classificação por tempo conectado',value='\n'.join(rows)))
        extra=[nick(n) for k,n in self.online.items() if k not in shown]
        if extra:
            fields.append(dict(name='Também em jogo' if shown else 'Em jogo',value='\n'.join(f'🟢  `{n}`' for n in extra)))
        elif not shown and self.live:
            fields.append(dict(name='Tripulação',value='Ninguém conectado no momento.'))
        footer='Atualizado a cada 15 min' if self.live else 'Atualizações pausadas'
        if shown and self.live:footer='Verde = online   •   '+footer
        embed=dict(author=self.board_author(opt,now),title=name,
                   description=status,color=0x42D8BC if self.live else 0x7775CD,
                   fields=fields,footer=dict(text=footer),
                   timestamp=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(now)))
        return dict(embeds=[embed],allowed_mentions={'parse':[]})

    def update_board(self,opt,name,limit,now,force=False):
        owner=opt['identity']+'/'+opt['channel']
        ready=opt.get('interactive') and getattr(self,'gateway','')=='Conectado'
        state=[bool(ready),owner,name,limit,self.live,bool(opt.get('ranking')),bool(opt.get('pin'))]
        elapsed=now-self.data.get('updated',0)
        mid=self.data.get('message') if self.data.get('boardOwner')==owner else None
        if not force and mid and self.data.get('boardState')==state and (not self.live or 0<=elapsed<900):
            return
        payload=self.scoreboard(opt,name,limit,now)
        from interacoes import buttons
        payload['components']=buttons() if ready else []
        if mid:
            try:result=send_bot(opt,payload,mid=mid)
            except ValueError as err:
                if '(404)' not in str(err):raise
                mid=None
        if not mid:
            result=send_bot(opt,payload)
            mid=snow(result['id'])
        channel=result.get('channel_id')
        guild=result.get('guild_id') or opt.get('guild')
        self.data.update(boardOwner=owner,message=mid,pinned=result.get('pinned',False),updated=now,boardState=state)
        if channel and guild:self.data['board']=f'https://discord.com/channels/{snow(guild)}/{snow(channel)}/{mid}'
        self.pin_error=''
        write(self.file,self.data)
        if opt.get('pin') and not self.data['pinned'] and opt.get('bot') and channel:
            try:
                request(f'https://discord.com/api/v10/channels/{snow(channel)}/messages/pins/{mid}','PUT',token=secret(opt['bot'],True))
                self.data['pinned']=True
            except ValueError:
                self.pin_error='Não foi possível fixar. Confira a permissão Fixar mensagens do bot.'
        write(self.file,self.data)

    def deliver(self,opt,name,limit,changes,now):
        if now<self.until:return
        if opt.get('bot') and opt.get('channel') and self.last:
            if changes and opt.get('joins'):
                memes=opt.get('memes',True)
                if self.arrivals:
                    text='\n'.join('🟢 '+n[:64] for n in self.arrivals)
                    self.notification(opt,name,limit,now,'🚀  Pouso confirmado! Quem trouxe oxigênio?',text,0x43dabb,'entrada.gif' if memes else None)
                if self.departures:
                    text='\n'.join(f'👋 {n[:64]}  •  {elapsed} na sessão' for n,elapsed in self.departures)
                    self.notification(opt,name,limit,now,'🌙  De volta à Terra • Fim de missão',text,0xff976b,'saida.gif' if memes else None)
            if opt.get('live'):
                self.update_board(opt,name,limit,now)
        if opt.get('grant') and now>=self.next:
            self.next=now+60
            for person in self.roster.values():
                key=self.reward(person,opt)
                if person.get('member') and person['seconds']>=opt['hours']*3600 and key not in person.get('awards',[]):
                    guild,role,member=map(snow,key.split('/'))
                    request(f'https://discord.com/api/v10/guilds/{guild}/members/{member}/roles/{role}','PUT',token=secret(opt['bot'],True))
                    person.setdefault('awards',[]).append(key)
                    write(self.file,self.data)
                    if opt.get('channel') and opt.get('milestones'):
                        card(opt,'🏅  Novo veterano na base!',person['name']+' alcançou '+str(opt['hours'])+' horas e recebeu o cargo de recompensa.',0xffba57)
        self.error=''
