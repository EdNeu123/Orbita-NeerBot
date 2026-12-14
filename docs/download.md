# Órbita + NeerBot · Downloads

Painel local de código aberto para servidores dedicados de ASTRONEER no Windows. O Órbita reúne monitoramento, gestão de jogadores, backups e integração opcional com o Discord.

> [!WARNING]
> **Instalador Windows em análise.** Em 14 de dezembro de 2026, o Microsoft Defender sinalizou o arquivo `Orbita-Setup.exe` como `Program:Win32/Wacapew.C!ml`. A causa ainda não foi determinada. Mantenha o bloqueio e não execute nem restaure o instalador. O ZIP atual contém o código-fonte e os recursos do projeto, sem o instalador sinalizado.

## Download para Windows

[**Baixar Órbita + NeerBot em ZIP**](https://github.com/EdNeu123/Orbita-NeerBot/archive/refs/heads/main.zip)

1. Instale o [Python 3.11 a 3.13 de 64 bits](https://www.python.org/downloads/windows/) com **Add Python to PATH**.
2. Na biblioteca da Steam, instale **ASTRONEER Dedicated Server** em Ferramentas. Abra uma vez e feche após a criação dos arquivos.
3. Extraia o ZIP inteiro em uma pasta nova. Abra `index.html` para ler o guia ou execute `Instalar.cmd` para criar um ambiente Python e baixar as bibliotecas pela internet.
4. Nas próximas vezes, use `Painel.cmd`. Mantenha o terminal aberto para os backups e o NeerBot.

O [GitHub Actions](https://github.com/EdNeu123/Orbita-NeerBot/actions/workflows/zip.yml) gera e verifica um ZIP do código-fonte. A automação não gera nem assina executáveis.

## Arquivos para consulta

- [Baixar o tutorial em português](../tutorial.mp4?raw=true) · 4min22s
- [Consultar o código-fonte no GitHub](https://github.com/EdNeu123/Orbita-NeerBot/tree/main)
- [Baixar código do painel](../painel.py?raw=true) · [Integração com o Discord](../comunidade.py?raw=true) · [Comandos do NeerBot](../interacoes.py?raw=true)
- [Licença MIT](../LICENSE) · [Política de privacidade](privacidade.md)

Os arquivos individuais servem para revisão do código. O projeto não distribui o jogo nem o servidor dedicado da Steam.

## Code signing policy

**Status · Unsigned.** The project is preparing an application to the [SignPath Foundation](https://signpath.org/). No current release has been signed by the Foundation. No approval or signing has been granted.

O antigo instalador não tem assinatura digital. A candidatura à SignPath Foundation está em preparação. Esta página será atualizada quando houver uma versão assinada disponível.

- **Manutenção e revisão do código** · [Eduardo Neumann](https://github.com/EdNeu123)
- **Responsável por aprovar versões para assinatura** · [Eduardo Neumann](https://github.com/EdNeu123)
- **Privacidade** · O painel mantém os registros no computador do anfitrião. A integração opcional com o Discord compartilha dados de presença e recompensas conforme a [política de privacidade](privacidade.md).
- **Contato** · <eduardo.neumann@idataconsultoria.online>

[Voltar à página inicial](../README.md)
