import os,re,winreg
from pathlib import Path

def find_root():
    override=os.environ.get('ASTRONEER_SERVER_DIR','').strip()
    if not override and Path('servidor.txt').is_file():
        override=Path('servidor.txt').read_text(encoding='utf-8-sig').strip()
    if override:return Path(override.strip('"')).resolve()
    steam=Path(os.environ.get('ProgramFiles(x86)','C:/Program Files (x86)'))/'Steam'
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as key:
            steam=Path(winreg.QueryValueEx(key,'SteamPath')[0])
    except OSError:pass
    libraries=[steam]
    config=steam/'steamapps/libraryfolders.vdf'
    if config.is_file():
        libraries.extend(Path(v.replace(chr(92)*2,chr(92))) for v in re.findall(r'"path"\s+"([^"]+)"',config.read_text(encoding='utf8')))
    for library in libraries:
        apps=library/'steamapps'
        manifest=apps/'appmanifest_728470.acf'
        if not manifest.is_file():continue
        folder=re.search(r'"installdir"\s+"([^"]+)"',manifest.read_text(encoding='utf8'))
        if folder and (apps/'common'/folder[1]/'AstroServer.exe').is_file():
            return (apps/'common'/folder[1]).resolve()
    return (steam/'steamapps/common/ASTRONEER Dedicated Server').resolve()
