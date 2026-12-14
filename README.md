<div align="center">

<img src="Faixa.png" width="100%" alt="NeerBot, o gato astronauta do Órbita">

# Órbita + NeerBot

**Seu servidor de ASTRONEER para até 8 jogadores, com backups e placar no Discord.**

[![Windows x64](https://img.shields.io/badge/Windows-10%20%7C%2011%20%C2%B7%20x64-0078D4?style=flat)](#instalacao)
[![Python](https://img.shields.io/badge/Python-3.11%20a%203.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/downloads/windows/)
[![discord.py](https://img.shields.io/badge/discord.py-2.7.1-5865F2?style=flat&logo=discord&logoColor=white)](https://pypi.org/project/discord.py/2.7.1/)
[![psutil](https://img.shields.io/badge/psutil-7.2.2-27806C?style=flat)](https://pypi.org/project/psutil/7.2.2/)
[![WebGL](https://img.shields.io/badge/WebGL-3D-7646BD?style=flat&logo=webgl&logoColor=white)](https://www.khronos.org/webgl/)
[![Licença MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-20B69E?style=flat)](LICENSE)

[![Baixar código-fonte](https://img.shields.io/badge/C%C3%B3digo_fonte-ZIP-087F71?style=for-the-badge)](https://github.com/EdNeu123/Orbita-NeerBot/archive/refs/heads/main.zip)
[![Assistir ao tutorial](https://img.shields.io/badge/Tutorial-4min22s-244875?style=for-the-badge&logo=youtube&logoColor=white)](./tutorial.mp4?raw=true)
[![Adicionar NeerBot](https://img.shields.io/badge/Adicionar_NeerBot-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.com/oauth2/authorize?client_id=1581780633758474444&integration_type=0&scope=bot%20applications.commands&permissions=117760)
[![Apoiar com Pix](https://img.shields.io/badge/Apoiar_com_Pix-164C50?style=for-the-badge&logo=pix&logoColor=48E5C2)](#apoie-o-projeto)

[Instalação](#instalacao) · [Jogar com amigos](#amigos) · [Backups](#backups) · [Discord](#discord) · [Dúvidas](#duvidas)

</div>

---

O **Órbita** roda no PC de quem hospeda a partida. Pelo navegador, você inicia o mundo, acompanha quem entrou e confere o uso de CPU e memória. Seus amigos entram pelo próprio jogo. Só o anfitrião precisa instalar o painel.

[![Visão geral do Órbita com gráfico de CPU, três jogadores e quatro backups de demonstração](docs/painel.jpg)](./tutorial.mp4?raw=true)

<div align="center"><sub>Painel em funcionamento com dados de demonstração · Clique na imagem para acessar o vídeo em português.</sub></div>

<a id="instalacao"></a>

## 🚀 Primeira partida

> [!WARNING]
> Em 14/12/2026 retiramos o instalador `Orbita-Setup.exe` após um alerta de gravidade alta do Microsoft Defender (`Program:Win32/Wacapew.C!ml`). Se você baixou a versão anterior, mantenha o bloqueio, não execute nem restaure o arquivo. Caso já tenha executado, faça uma verificação completa com o Defender atualizado. A causa está em análise.

**Requisitos** · Windows 10 ou 11 de 64 bits, Steam e [Python 3.11 a 3.13](https://www.python.org/downloads/windows/). Marque **Add Python to PATH** ao instalar o Python.

1. **Prepare o servidor.** Na biblioteca da Steam, habilite o filtro **Ferramentas**. Instale **ASTRONEER Dedicated Server**, execute uma vez e feche depois que os arquivos forem criados.
2. **[Baixe o código-fonte em ZIP](https://github.com/EdNeu123/Orbita-NeerBot/archive/refs/heads/main.zip)** e extraia tudo em uma pasta nova. Abra `index.html` para consultar o guia. O pacote atual não inclui o instalador executável.
3. **Abra o painel.** Execute `Instalar.cmd` para criar o ambiente Python e baixar as dependências. Nos próximos acessos use `Painel.cmd`. O painel abre em [127.0.0.1:8788](http://127.0.0.1:8788/).
4. **Configure a partida.** Com o servidor parado, escolha o endereço de rede, o nome, de 1 a 8 vagas e uma senha opcional. Clique em **Salvar configuração** e depois em **Iniciar**.

> [!TIP]
> Para deixar o mundo disponível enquanto você sai do jogo, mantenha o PC ligado, sem suspensão, com o servidor e o terminal do painel em execução.

<a id="amigos"></a>

## 🪐 Como reunir a tripulação

| Quem hospeda | Quem entra |
| --- | --- |
| No [Radmin VPN](https://www.radmin-vpn.com/br/help/), escolha **Criar rede**. Compartilhe os dados em particular. | Instale o Radmin VPN e use **Entrar em rede** com os dados do anfitrião. |
| Em **Configurações**, clique em **Usar IP do Radmin**. Confira o IPv4, salve e inicie o servidor. | Confira se o PC do anfitrião aparece na mesma rede. |
| Clique em **Copiar convite**. Envie a senha do jogo separadamente. | No ASTRONEER, abra **Lista de servidores → Adicione um servidor dedicado**, cole o endereço com a porta `8777` e entre. |

O anfitrião confirma a entrada na lista **Tripulação**. A indicação **Porta UDP ativa** mostra que o servidor está escutando localmente.

<a id="backups"></a>

## 💾 Antes de arriscar o mundo

Ao salvar as configurações, o Órbita define o salvamento do jogo a cada **5 minutos**. Com o servidor ativo e um mundo salvo, o painel cria cópias locais a cada **30 minutos**.

| Quero… | O que fazer |
| --- | --- |
| Guardar o progresso agora | Abra **Backups → Criar cópia**. Guarde outra cópia em um disco separado. |
| Conferir uma cópia durante a partida | Escolha a data e clique em **Testar cópia**. O painel restaura em uma pasta temporária e compara os arquivos por SHA-256. Só abrir o mundo no jogo confirma que ele carrega. |
| Voltar a uma data anterior | Avise o grupo, pare o servidor e crie uma cópia atual. Selecione a data desejada, confirme **Restaurar** e inicie de novo. A restauração substitui todos os mundos ativos. |

<a id="discord"></a>

## 🐾 NeerBot no Discord

<img align="right" src="NeerBot.png" width="112" alt="NeerBot">

O NeerBot mostra quem está online, anuncia entradas e saídas com GIFs e atualiza o mesmo placar a cada **15 minutos**. Você também pode premiar quem alcançar uma meta, como **50 horas** no servidor.

**Para adicionar o aplicativo**, use o botão **Adicionar NeerBot** no topo, escolha a comunidade e confirme as permissões. É preciso ter permissão para gerenciar o servidor do Discord. Os jogadores não precisam fornecer tokens.

**Para ativar o placar**, o operador do bot precisa conectar o painel e definir o canal de avisos. Esta versão atende uma comunidade e um canal por instalação. A autorização no Discord, sozinha, não vincula a partida.

<details>
<summary>Configurar comandos e recompensas como operador</summary>

- Em **NeerBot → Avançado**, configure apenas um bot que você administra. Salve e use **Verificar acesso**. Nunca publique o token.
- Ative as interações e registre `/neerbot` uma vez. Deixe **Interactions Endpoint URL** vazio para usar o Gateway.
- Para fixar o placar, permita **Fixar mensagens**. Para recompensas, permita **Gerenciar cargos** e posicione o cargo do bot acima do cargo de recompensa.
- Confirme cada vínculo entre jogador e usuário do Discord. As horas incluem inatividade e contam a partir das leituras do painel, sem importar o histórico da Steam.

</details>

<a id="duvidas"></a>

## 💬 Dúvidas frequentes

<details>
<summary>O servidor não apareceu. Onde começo?</summary>

Confirme que todos estão na mesma rede e que o convite usa o IPv4 do anfitrião. Para acesso pela internet sem VPN, consulte o [guia do servidor dedicado](https://astroneer.space/dedicatedserver/). O jogo usa UDP 8777. Mantenha o painel TCP 8788 e o console TCP 28777 restritos ao computador local.

</details>

<details>
<summary>O painel não encontrou a instalação da Steam.</summary>

Crie `servidor.txt` ao lado de `Painel.cmd` e escreva em uma linha o caminho completo da pasta que contém `AstroServer.exe`. Abra o painel novamente.

</details>

<details>
<summary>Posso executar pelo código-fonte?</summary>

Sim. Instale Python de 64 bits entre 3.11 e 3.13 com a opção de adicionar ao PATH. Extraia o projeto e execute `Instalar.cmd`. Nas próximas vezes, use `Painel.cmd`. Abra `index.html` diretamente para consultar o guia sem iniciar o servidor.

O painel usa [Python e psutil](requirements.txt) para acompanhar o processo do jogo, WebGL para a cena 3D e discord.py para as interações. O histórico dos gráficos reúne até 24 horas de amostras coletadas com a página aberta.

</details>

<a id="apoie-o-projeto"></a>

## 💚 Apoiar com Pix

Se o Órbita ajudou sua turma, escolha um valor para abrir o QR Code e o código Pix Copia e Cola.

[![Doar R$ 20](https://img.shields.io/badge/Pix-R%24_20-087F71?style=for-the-badge&logo=pix&logoColor=white)](docs/pix-20.md)
[![Doar R$ 50](https://img.shields.io/badge/Pix-R%24_50-087F71?style=for-the-badge&logo=pix&logoColor=white)](docs/pix-50.md)
[![Doar R$ 100](https://img.shields.io/badge/Pix-R%24_100-087F71?style=for-the-badge&logo=pix&logoColor=white)](docs/pix-100.md)

Confira o nome **Eduardo Jhonathan Passos Neumann** e o valor no aplicativo do banco antes de confirmar. Todas as funções são gratuitas.

---

**[Licença MIT](LICENSE)** · Eduardo Jhonathan Passos Neumann

A licença cobre o código original do Órbita. Bibliotecas, marcas e conteúdos de terceiros mantêm suas próprias licenças. Projeto independente, sem afiliação com a System Era Softworks ou o Discord.

