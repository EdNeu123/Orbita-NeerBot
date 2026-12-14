"""Interações privadas do NeerBot via Discord Gateway, sem ler mensagens."""
import asyncio
import time
from comunidade import secret, API, snow, request, duration

MENU = {
    'online': 'Tripulação',
    'top': 'Ranking',
    'eu': 'Minhas horas',
    'meta': 'Meta',
    'ajuda': 'Ajuda',
}

def buttons():
    return [{'type':1,'components':[
        dict(type=2,style=1 if key=='online' else 2,label=label,custom_id='orbita:'+key)
        for key,label in MENU.items()]}]

def register(opt):
    app=snow(opt['identity'])
    guild=snow(opt['guild'])
    command=dict(name='neerbot', type=1, description='Consultar a tripulação, o ranking e suas horas',
        options=[dict(type=3,name='consulta',description='O que você quer consultar?',
            choices=[dict(name=v,value=k) for k,v in MENU.items()])])
    request(f'{API}/applications/{app}/guilds/{guild}/commands','POST',command,token=secret(opt['bot'],True))

def clean(name):
    return ' '.join(name.replace(chr(96),'′').split())[:36]

def answer(key,user,opt,people,live,fresh,limit):
    online=[v for v in people if v['online']]
    goal=opt.get('hours') or 50
    if key=='online':
        if not fresh:return 'Sinal indisponível','Aguardando a próxima leitura do servidor.'
        if not live:return 'Base em repouso','O servidor está desligado.'
        rows=['🟢  '+chr(96)+clean(x['name'])+chr(96) for x in online]
        return f'Tripulação  •  {len(online)}/{limit} online','\n'.join(rows) or 'A base está vazia. Quem chega primeiro?'
    if key=='top':
        if not opt.get('ranking'):return 'Ranking privado','O responsável desativou a classificação.'
        rows=[f"{i:02}   "+chr(96)+clean(v['name'])+chr(96)+'   ·   '+duration(v['seconds']) for i,v in enumerate(people[:5],1)]
        return 'Top 5  •  Horas na base','\n'.join(rows) or 'O placar começa na primeira conexão.'
    if key=='eu':
        player=next((x for x in people if x.get('member')==user),None)
        if not player:return 'Conta sem vínculo','Peça ao administrador para vincular seu ID do Discord em NeerBot → Horas da tripulação. Nunca envie senhas ou tokens.'
        sec=player['seconds']
        n=min(10,int(sec*10/(goal*3600)))
        info='Cargo concedido.' if player['awarded'] else ('Meta atingida!' if n==10 else 'Faltam '+duration(goal*3600-sec)+'.')
        return 'Seu tempo de missão',f"**{duration(sec)}** de {goal}h\n"+'▰'*n+'▱'*(10-n)+'\n'+info
    if key=='meta':
        return f'Meta da tripulação  •  {goal}h',('A recompensa automática está ativa para contas vinculadas.' if opt.get('grant') else 'A entrega de cargos está desativada.')+' O painel conta o tempo conectado, inclusive ocioso.'
    return 'Manual do NeerBot','Escolha um botão ou use /neerbot. Só você vê esta resposta. O tempo é medido pelo painel local, não pela Steam.'

def run(options,community,slots,lock):
    try:
        import discord
    except ImportError:
        community.gateway='Instale as dependências com Instalar.cmd'
        return
    class Neer(discord.Client):
        async def on_ready(self):
            community.gateway='Conectado'
        async def on_disconnect(self):
            community.gateway='Reconectando'
        async def on_interaction(self,i):
            data=i.data or {}
            if i.type==discord.InteractionType.component and data.get('custom_id','').startswith('orbita:'):
                key=data['custom_id'].split(':',1)[1]
            elif i.type==discord.InteractionType.application_command and data.get('name')=='neerbot':
                key=(data.get('options') or [{}])[0].get('value','online')
            else:return
            if not options.get('interactive') or str(i.guild_id)!=options.get('guild') or str(i.channel_id)!=options.get('channel'):
                await i.response.send_message('Use o canal configurado do NeerBot.',ephemeral=True)
                return
            await i.response.defer(ephemeral=True,thinking=True)
            def snapshot():
                with lock:
                    if str(i.guild_id)!=options.get('guild') or str(i.channel_id)!=options.get('channel'):
                        return 'Canal alterado','Tente novamente no canal configurado.'
                    return answer(key,str(i.user.id),options,community.view(options)['people'],community.live,
                                  0<=time.time()-community.last<45,slots())
            title,body=await asyncio.to_thread(snapshot)
            embed=discord.Embed(title=title,description=body,color=0x42d8bc)
            embed.set_footer(text='NeerBot   •   Órbita')
            view=discord.ui.View(timeout=180)
            for b in buttons()[0]['components']:
                view.add_item(discord.ui.Button(label=b['label'],custom_id=b['custom_id'],style=discord.ButtonStyle(b['style'])))
            await i.followup.send(embed=embed,view=view,ephemeral=True,allowed_mentions=discord.AllowedMentions.none())

    async def monitor():
        while True:
            current=options.copy()
            if not current.get('interactive') or not current.get('bot'):
                community.gateway='Desativado'
                await asyncio.sleep(3)
                continue
            try:
                community.gateway='Conectando'
                async with Neer(intents=discord.Intents.none(),activity=discord.Game(name='ASTRONEER • /neerbot')) as bot:
                    task=asyncio.create_task(bot.start(secret(current['bot'],True)))
                    while not task.done() and all(current.get(k)==options.get(k) for k in ('bot','interactive','guild','channel')):
                        await asyncio.sleep(3)
                    await bot.close()
                    await task
            except Exception:
                community.gateway='Falha ao conectar. Confira o token e o Gateway.'
                await asyncio.sleep(45)
    asyncio.run(monitor())
