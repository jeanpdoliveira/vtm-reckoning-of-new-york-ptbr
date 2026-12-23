"""Localiza a instalacao do jogo e descobre onde mora o texto.

Nada aqui e cravado em caminho, path_id ou nome de arquivo com hash: tudo e
descoberto por conteudo, para funcionar em Steam, GOG e Epic, no Windows,
Linux e Mac, e sobreviver a uma atualizacao do jogo.
"""

import os
import platform
import re
import sys
from pathlib import Path

PADRAO_JOGO = re.compile(r"reckoning.*new.*york", re.I)


def _e_dir(p):
    """is_dir() sem estourar.

    No Windows, tocar num drive de rede caido ou num leitor de cartao vazio
    levanta OSError em vez de devolver False.
    """
    try:
        return p.is_dir()
    except OSError:
        return False


# --------------------------------------------------------------------------
# achar a instalacao
# --------------------------------------------------------------------------

def _steam_do_registro():
    """Le o caminho da Steam no registro do Windows.

    Cobre tanto a chave do usuario quanto a da maquina. A Steam e 32-bit e
    grava em WOW6432Node, por isso a flag KEY_WOW64_32KEY num Python 64-bit.
    """
    achados = []
    try:
        import winreg
    except ImportError:
        return achados

    chaves = [
        (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath", 0),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam", "InstallPath",
         getattr(winreg, "KEY_WOW64_32KEY", 0)),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath", 0),
    ]
    for raiz, sub, valor, flag in chaves:
        try:
            with winreg.OpenKey(raiz, sub, 0, winreg.KEY_READ | flag) as k:
                p = Path(winreg.QueryValueEx(k, valor)[0])
                if _e_dir(p):
                    achados.append(p)
        except OSError:
            continue
    return achados


def _raizes_steam():
    lar = Path.home()
    so = platform.system()
    cands = []
    if so == "Windows":
        cands += _steam_do_registro()
        for env in ("ProgramFiles(x86)", "ProgramFiles"):
            base = os.environ.get(env)
            if base:
                cands.append(Path(base) / "Steam")
        for letra in "CDEFGH":
            cands.append(Path(f"{letra}:/Steam"))
            cands.append(Path(f"{letra}:/SteamLibrary"))
    elif so == "Darwin":
        cands.append(lar / "Library/Application Support/Steam")
    else:
        cands += [
            lar / ".steam/steam",
            lar / ".local/share/Steam",
            lar / ".var/app/com.valvesoftware.Steam/.local/share/Steam",
            lar / ".steam/root",
        ]
    vistos, saida = set(), []
    for c in cands:
        if _e_dir(c) and str(c) not in vistos:
            vistos.add(str(c))
            saida.append(c)
    return saida


def _bibliotecas_steam(raiz):
    """Le libraryfolders.vdf para achar bibliotecas em outros discos."""
    libs = [raiz]
    vdf = raiz / "steamapps" / "libraryfolders.vdf"
    try:
        if not vdf.is_file():
            return libs
        txt = vdf.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return libs
    # no VDF as barras vem escapadas: "C:\\Program Files (x86)\\Steam"
    for m in re.finditer(r'"path"\s+"([^"]+)"', txt):
        p = Path(m.group(1).replace("\\\\", "\\"))
        if _e_dir(p):
            libs.append(p)
    return libs


def _outras_lojas():
    lar = Path.home()
    so = platform.system()
    cands = []
    if so == "Windows":
        for env in ("ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(env)
            if base:
                cands += [Path(base) / "Epic Games", Path(base) / "GOG Galaxy" / "Games"]
        for letra in "CDEFGH":
            cands += [Path(f"{letra}:/GOG Games"), Path(f"{letra}:/Epic Games")]
    else:
        cands += [lar / "GOG Games", lar / "Games"]
    return [c for c in cands if _e_dir(c)]


def _valido(pasta):
    """Um diretorio so vale se tiver o *_Data/data.unity3d dentro."""
    try:
        for d in pasta.iterdir():
            if d.is_dir() and d.name.endswith("_Data") and (d / "data.unity3d").is_file():
                return True
    except OSError:
        pass
    return False


def _limpar_caminho(bruto):
    """Normaliza o que o usuario colou.

    No Windows e comum colar entre aspas e com barra final; o parser de argv
    da CRT entrega \\" como aspa literal, o que gruda uma aspa no fim do
    caminho e faz o Path apontar para lugar nenhum.
    """
    c = str(bruto).strip().strip('"').strip("'").strip()
    limpo = c.rstrip("\\/")
    return limpo or c


def _pasta_do_programa():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(sys.argv[0]).resolve().parent


def localizar_jogo(caminho=None):
    """Devolve a pasta raiz do jogo, ou levanta erro explicando o que fazer."""
    if caminho:
        p = Path(_limpar_caminho(caminho)).expanduser()
        try:
            p = p.resolve()
        except OSError:
            pass
        if not _valido(p):
            raise SystemExit(
                f"A pasta indicada nao parece ser a do jogo:\n  {p}\n"
                "Esperava encontrar dentro dela uma subpasta terminada em _Data\n"
                "com o arquivo data.unity3d."
            )
        return p

    # rodando de dentro da pasta do jogo? (o usuario largou o patcher la)
    aqui = _pasta_do_programa()
    for p in (aqui, aqui.parent, aqui.parent.parent):
        if _valido(p):
            return p

    procurar = []
    for raiz in _raizes_steam():
        for lib in _bibliotecas_steam(raiz):
            procurar.append(lib / "steamapps" / "common")
    procurar += _outras_lojas()

    for base in procurar:
        if not _e_dir(base):
            continue
        try:
            for d in base.iterdir():
                if d.is_dir() and PADRAO_JOGO.search(d.name) and _valido(d):
                    return d
        except OSError:
            continue

    if getattr(sys, "frozen", False):
        raise SystemExit(
            "Nao encontrei a instalacao do jogo automaticamente.\n\n"
            "Volte ao menu e escolha a opcao 4 para colar o caminho da pasta\n"
            "do jogo. Ela e a pasta que contem 'VtM Reckoning of New York.exe',\n"
            "algo como:\n"
            "  C:\\Program Files (x86)\\Steam\\steamapps\\common\\"
            "Vampire The Masquerade - Reckoning of New York"
        )
    raise SystemExit(
        "Nao encontrei a instalacao do jogo automaticamente.\n"
        "Rode indicando a pasta, por exemplo:\n"
        '  python aplicar.py --jogo "C:\\Program Files (x86)\\Steam\\steamapps\\'
        'common\\Vampire The Masquerade - Reckoning of New York"'
    )


def pasta_dados(jogo):
    for d in sorted(jogo.iterdir()):
        if d.is_dir() and d.name.endswith("_Data") and (d / "data.unity3d").is_file():
            return d
    raise SystemExit(f"nao achei a pasta *_Data em {jogo}")


# --------------------------------------------------------------------------
# descobrir onde o texto mora
# --------------------------------------------------------------------------

def arquivos_candidatos(dados):
    """data.unity3d + todos os bundles do Addressables."""
    arqs = [dados / "data.unity3d"]
    aa = dados / "StreamingAssets" / "aa"
    if _e_dir(aa):
        arqs += sorted(aa.rglob("*.bundle"))
    arqs += sorted(dados.glob("*.assets"))
    saida = []
    for a in arqs:
        try:
            if a.is_file():
                saida.append(a)
        except OSError:
            continue
    return saida


def descobrir_assets(dados, ao_vivo=None):
    """Acha TODAS as copias do I2Languages.

    O jogo guarda o mesmo asset em mais de um lugar. Patchear so uma faz o
    jogo abrir normal e continuar no idioma antigo, sem erro nenhum no log --
    por isso aqui a varredura cobre tudo e devolve a lista inteira.
    """
    import UnityPy
    from . import i2

    achados = []
    for arq in arquivos_candidatos(dados):
        if ao_vivo:
            ao_vivo(arq.name)
        try:
            env = UnityPy.load(arq.read_bytes())
        except Exception:
            continue
        for obj in env.objects:
            if obj.type.name != "MonoBehaviour":
                continue
            try:
                raw = obj.get_raw_data()
            except Exception:
                continue
            if i2.eh_i2languages(raw):
                achados.append({"arquivo": arq, "path_id": obj.path_id, "tamanho": len(raw)})
    return achados
