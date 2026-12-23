#!/usr/bin/env python3
"""Tradução pt-BR — Vampire: The Masquerade: Reckoning of New York

Aplica a tradução para português do Brasil na SUA cópia do jogo.
Nenhum arquivo do jogo é distribuído: este pacote contém apenas o texto
traduzido, e ele é aplicado na instalação que já está no seu computador.

    python aplicar.py               aplica a tradução
    python aplicar.py --restaurar   desfaz e volta ao original
    python aplicar.py --verificar   mostra o estado atual
    python aplicar.py --jogo CAMINHO   indica a pasta do jogo manualmente

Desenho: NADA é escrito antes de todos os arquivos serem lidos, validados e
os bytes novos montados em memória. Se qualquer coisa falhar na escrita, os
arquivos já gravados voltam ao original automaticamente.
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

CONGELADO = getattr(sys, "frozen", False)


def _pasta_recursos():
    """Onde ficam os dados embutidos (dentro do .exe quando congelado)."""
    if CONGELADO:
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    return Path(__file__).resolve().parent


if not CONGELADO:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

# o console do Windows pode estar em cp1252 e engasgar com acento
for _fluxo in (sys.stdout, sys.stderr):
    try:
        _fluxo.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from vtmptbr import catalogo, i2, jogo as loc  # noqa: E402

TRADUCOES = _pasta_recursos() / "dados" / "traducoes.json"
NOME_BACKUP = "traducao-ptBR-backup"

TERMO_ROTULO = "UI/Settings/Language_FR"
ROTULO = "Português (Brasil)"
IDIOMA_ORIGINAL = "French"
SLOT = 1  # o slot do francês, que a tradução ocupa


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _como_desfazer():
    if CONGELADO:
        return "abra este mesmo programa e escolha a opção 2 (Desfazer)"
    return "rode: python aplicar.py --restaurar"


def _gravar_json(caminho, dados):
    """Grava de forma atômica: arquivo temporário, fsync, replace."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(caminho.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, caminho)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _gravar_bytes(caminho, dados):
    """Grava de forma atômica, no mesmo volume do destino."""
    fd, tmp = tempfile.mkstemp(dir=str(caminho.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(dados)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, caminho)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _escrevivel(caminho):
    """O arquivo pode ser aberto para escrita agora?

    No Windows, arquivo aberto pelo jogo fica travado e a escrita falharia no
    meio do processo.
    """
    try:
        with open(caminho, "r+b"):
            return True
    except PermissionError:
        return False
    except OSError:
        return True


def _conferir_compatibilidade(dados):
    """Recusa versões que não sejam a esperada, em vez de corromper."""
    if not dados["termos"]:
        return "o asset de textos veio vazio"
    slots = {len(t["idiomas"]) for t in dados["termos"]}
    if slots != {2}:
        return f"esperava 2 idiomas por termo, encontrei {sorted(slots)}"
    if b"English" not in dados["cauda"]:
        return "não encontrei o inglês na lista de idiomas"
    if IDIOMA_ORIGINAL.encode() not in dados["cauda"]:
        return ("não encontrei o francês na lista de idiomas "
                "(o jogo já está traduzido, ou é outra versão)")
    return None


def _aplicar_no_asset(dados, trad):
    aplicados = ingles = 0
    for t in dados["termos"]:
        nome = t["termo"]
        if nome == TERMO_ROTULO:
            t["idiomas"][0] = ROTULO
            t["idiomas"][SLOT] = ROTULO
            continue
        pt = trad.get(nome, "")
        if pt.strip():
            t["idiomas"][SLOT] = pt
            aplicados += 1
        else:
            # sem tradução, cai para o inglês; nunca deixa francês na tela
            t["idiomas"][SLOT] = t["idiomas"][0]
            ingles += 1
    dados["cauda"] = i2.substituir_na_cauda(dados["cauda"], IDIOMA_ORIGINAL, ROTULO)
    return aplicados, ingles


# --------------------------------------------------------------------------
# aplicar
# --------------------------------------------------------------------------

def comando_aplicar(args):
    import UnityPy

    if not TRADUCOES.is_file():
        raise SystemExit(f"falta o arquivo de traduções: {TRADUCOES}")
    trad = json.loads(TRADUCOES.read_text(encoding="utf-8"))
    print(f"traduções carregadas: {len(trad):,} termos\n")

    raiz = loc.localizar_jogo(args.jogo)
    dados_dir = loc.pasta_dados(raiz)
    print(f"jogo encontrado em:\n  {raiz}\n")

    # O backup mora junto do JOGO, nunca junto do .exe: se o usuário rodar o
    # executável de dentro do visualizador de ZIP, a pasta do .exe é temporária
    # e o backup sumiria, levando junto a única forma de desfazer.
    backup = raiz / NOME_BACKUP
    estado = backup / "estado.json"

    print("procurando o texto do jogo (todas as cópias)...")
    achados = loc.descobrir_assets(dados_dir)
    if not achados:
        raise SystemExit(
            "não encontrei o texto do jogo nesta instalação.\n"
            "Talvez seja uma versão diferente da que esta tradução suporta."
        )
    for a in achados:
        print(f"  {a['arquivo'].name}")
    print()

    conhecidos = {}
    if estado.is_file():
        try:
            reg = json.loads(estado.read_text(encoding="utf-8"))
            conhecidos = {i["rel"]: i.get("sha_aplicado") for i in reg.get("arquivos", [])}
        except (OSError, ValueError, KeyError):
            conhecidos = {}

    catalogo_arq = dados_dir / "StreamingAssets" / "aa" / "catalog.json"
    bkp_cat = backup / "catalog.json.original"

    # ---------------------------------------------------------------- FASE 1
    # somente leitura: valida tudo e monta os bytes novos em memória.
    # Nenhum arquivo do jogo é tocado nesta fase.
    print("validando os arquivos (nada é alterado ainda)...")
    plano = []
    for a in achados:
        arq = a["arquivo"]
        rel = str(arq.relative_to(dados_dir).as_posix())
        bkp = backup / "arquivos" / rel

        atual = sha(arq)
        if bkp.exists():
            if atual != sha(bkp) and atual != conhecidos.get(rel):
                raise SystemExit(
                    f"O arquivo do jogo mudou desde o backup:\n  {arq.name}\n"
                    "Provavelmente o jogo foi atualizado. Use a opção de desfazer\n"
                    "para voltar ao original antes de aplicar de novo.\n"
                    "Nada foi alterado."
                )
            fonte = bkp
        else:
            fonte = arq

        # bytes, nao caminho: com caminho o UnityPy deixa o arquivo aberto e,
        # no Windows, o os.replace por cima dele da "Acesso negado" (WinError 5)
        env = UnityPy.load(fonte.read_bytes())
        obj = next((o for o in env.objects
                    if o.type.name == "MonoBehaviour" and o.path_id == a["path_id"]), None)
        if obj is None:
            raise SystemExit(f"{arq.name}: não reencontrei o texto do jogo. Nada foi alterado.")

        raw = obj.get_raw_data()
        d = i2.parse(raw)
        if i2.serialize(d) != raw:
            raise SystemExit(
                f"{arq.name}: não consigo reescrever este arquivo com segurança.\n"
                "Nada foi alterado."
            )
        problema = _conferir_compatibilidade(d)
        if problema:
            raise SystemExit(
                "Esta versão do jogo não é compatível com a tradução.\n"
                f"  motivo: {problema}\nNada foi alterado."
            )

        aplicados, ingles = _aplicar_no_asset(d, trad)
        obj.set_raw_data(i2.serialize(d))
        # save() DEVOLVE os bytes; ignorar o retorno gera arquivo idêntico
        # ao original, em silêncio
        novos = env.file.save(packer="original")
        plano.append({"arq": arq, "rel": rel, "bkp": bkp, "fonte": fonte,
                      "bytes": novos, "aplicados": aplicados, "ingles": ingles})
        print(f"  {arq.name}: {aplicados:,} em português, {ingles:,} em inglês")

    # tudo precisa estar destravado ANTES de escrever o primeiro byte
    travados = [p["arq"].name for p in plano if not _escrevivel(p["arq"])]
    if catalogo_arq.is_file() and not _escrevivel(catalogo_arq):
        travados.append(catalogo_arq.name)
    if travados:
        raise SystemExit(
            "Não consigo escrever nestes arquivos:\n  " + "\n  ".join(travados) +
            "\n\nO jogo provavelmente está aberto. Feche o jogo (e o launcher da\n"
            "Steam, se estiver verificando arquivos) e rode de novo.\n"
            "Nada foi alterado."
        )
    try:
        (backup / "arquivos").mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise SystemExit(f"não consigo criar a pasta de backup em {backup}: {e}\n"
                         "Nada foi alterado.")

    # ---------------------------------------------------------------- FASE 2
    # escrita, com rollback automático se algo falhar no meio
    registro = {"jogo": str(raiz), "dados": str(dados_dir), "arquivos": []}
    _gravar_json(estado, registro)          # registro ANTES de tocar no jogo
    escritos = []
    try:
        for p in plano:
            if not p["bkp"].exists():
                p["bkp"].parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p["fonte"], p["bkp"])
            _gravar_bytes(p["arq"], p["bytes"])
            escritos.append(p)
            registro["arquivos"].append({"rel": p["rel"], "sha_aplicado": sha(p["arq"])})
            _gravar_json(estado, registro)

        if catalogo_arq.is_file():
            if not bkp_cat.exists():
                shutil.copy2(catalogo_arq, bkp_cat)
            # uma única escrita cobrindo TODOS os bundles: ajustar um de cada
            # vez, sempre partindo do backup, apagaria o ajuste anterior
            pedidos = []
            for p in plano:
                h = catalogo.hash_do_bundle(p["arq"].name)
                if h:
                    pedidos.append((h, p["arq"].stat().st_size))
            if pedidos:
                feitos = catalogo.ajustar(catalogo_arq, bkp_cat, pedidos)
                for h, tam in pedidos:
                    if not catalogo.conferir(catalogo_arq, h, tam):
                        raise RuntimeError("o ajuste do catálogo não confirmou")
                if feitos:
                    print(f"\ncatálogo: verificação de CRC desligada para "
                          f"{feitos} bundle(s)")
                registro["catalogo"] = True
                _gravar_json(estado, registro)

    except BaseException as e:
        print(f"\nFALHOU no meio da instalação: {e}", file=sys.stderr)
        print("desfazendo o que já foi escrito...", file=sys.stderr)
        for p in reversed(escritos):
            try:
                if p["bkp"].exists():
                    shutil.copy2(p["bkp"], p["arq"])
            except OSError:
                print(f"  não consegui restaurar {p['arq'].name}", file=sys.stderr)
        try:
            if bkp_cat.exists() and catalogo_arq.is_file():
                shutil.copy2(bkp_cat, catalogo_arq)
        except OSError:
            pass
        raise SystemExit(
            "A instalação foi desfeita e o jogo está como estava.\n"
            "Se ainda parecer estranho, use a verificação de integridade da Steam."
        )

    print("\n" + "=" * 60)
    print("Tradução aplicada.")
    print('No jogo: Settings > Language > "Português (Brasil)"')
    print(f"Para desfazer: {_como_desfazer()}")
    print(f"Backup dos originais: {backup}")
    print("=" * 60)


# --------------------------------------------------------------------------
# restaurar
# --------------------------------------------------------------------------

def comando_restaurar(args):
    raiz = None
    try:
        raiz = loc.localizar_jogo(args.jogo)
    except SystemExit:
        pass

    backup = (raiz / NOME_BACKUP) if raiz else None
    if backup is None or not backup.is_dir():
        raise SystemExit(
            "não encontrei o backup dos arquivos originais.\n"
            "Alternativa: na Steam, botão direito no jogo > Propriedades >\n"
            "Arquivos instalados > Verificar integridade dos arquivos."
        )

    dados_dir = loc.pasta_dados(raiz)
    base = backup / "arquivos"
    itens = sorted(base.rglob("*")) if base.is_dir() else []
    itens = [p for p in itens if p.is_file()]

    alvos = []
    for bkp in itens:
        alvos.append((bkp, dados_dir / bkp.relative_to(base)))
    bkp_cat = backup / "catalog.json.original"
    if bkp_cat.is_file():
        alvos.append((bkp_cat, dados_dir / "StreamingAssets" / "aa" / "catalog.json"))

    if not alvos:
        raise SystemExit(f"a pasta de backup está vazia: {backup}")

    travados = [d.name for _, d in alvos if d.exists() and not _escrevivel(d)]
    if travados:
        raise SystemExit(
            "Não consigo escrever nestes arquivos:\n  " + "\n  ".join(travados) +
            "\n\nFeche o jogo e tente de novo. Nada foi alterado."
        )

    feitos, falhos = 0, []
    for bkp, destino in alvos:
        try:
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(bkp, destino)
            print(f"restaurado: {destino.name}")
            feitos += 1
        except OSError as e:
            falhos.append(f"{destino.name}: {e}")

    if falhos:
        raise SystemExit(
            "\nReversão PARCIAL — estes arquivos não voltaram:\n  " + "\n  ".join(falhos) +
            "\n\nUse a verificação de integridade da Steam para completar."
        )
    print(f"\nJogo de volta ao original ({feitos} arquivos).")


# --------------------------------------------------------------------------
# verificar / autoteste
# --------------------------------------------------------------------------

def comando_verificar(args):
    import UnityPy
    raiz = loc.localizar_jogo(args.jogo)
    dados_dir = loc.pasta_dados(raiz)
    print(f"jogo: {raiz}\n")
    for a in loc.descobrir_assets(dados_dir):
        env = UnityPy.load(a["arquivo"].read_bytes())
        obj = next(o for o in env.objects
                   if o.type.name == "MonoBehaviour" and o.path_id == a["path_id"])
        d = i2.parse(obj.get_raw_data())
        idi = {t["termo"]: t["idiomas"] for t in d["termos"]}
        rotulo = idi.get(TERMO_ROTULO, ["", ""])[SLOT]
        print(f"{a['arquivo'].name}")
        print(f"  termos: {len(d['termos']):,} | idioma no slot 2: {rotulo!r} | "
              f"{'TRADUZIDO' if rotulo == ROTULO else 'original'}")
    backup = raiz / NOME_BACKUP
    print(f"\nbackup: {'existe em ' + str(backup) if backup.is_dir() else 'ausente'}")


def comando_autoteste(args):
    """Exercita o que o empacotamento pode ter quebrado, sem tocar no jogo.

    Usado pelo CI: sem isto, o teste de fumaça sai antes de importar UnityPy e
    não prova nada sobre os binários nativos embutidos.
    """
    print("autoteste do empacotamento")
    import UnityPy
    print(f"  UnityPy importado: {UnityPy.__version__}")
    from UnityPy.helpers import TypeTreeHelper  # noqa: F401
    print("  helpers nativos: ok")
    trad = json.loads(TRADUCOES.read_text(encoding="utf-8"))
    print(f"  traduções embutidas: {len(trad):,} termos")
    if len(trad) < 1000:
        raise SystemExit(f"traduções incompletas: {len(trad)}")
    for mod in (i2, loc, catalogo):
        print(f"  módulo {mod.__name__}: ok")
    amostra = i2.NOME_ASSET
    if not amostra:
        raise SystemExit("constantes do módulo i2 não carregaram")
    print("  ROTULO:", ROTULO)   # prova que acento sai no console
    print("\nautoteste OK")
    return 0


# --------------------------------------------------------------------------
# interface
# --------------------------------------------------------------------------

MENU = """
============================================================
  Tradução em Português do Brasil
  Vampire: The Masquerade: Reckoning of New York
============================================================

  1) Aplicar a tradução
  2) Desfazer e voltar ao original
  3) Ver o estado atual
  4) Indicar a pasta do jogo manualmente
  5) Sair

"""


def _menu_interativo(args):
    while True:
        print(MENU)
        if args.jogo:
            print(f"  (pasta informada: {args.jogo})\n")
        try:
            escolha = input("  Escolha uma opção (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        print()
        try:
            if escolha == "1":
                comando_aplicar(args)
            elif escolha == "2":
                comando_restaurar(args)
            elif escolha == "3":
                comando_verificar(args)
            elif escolha == "4":
                try:
                    bruto = input("  Cole o caminho da pasta do jogo: ")
                except (EOFError, KeyboardInterrupt):
                    return 0
                args.jogo = bruto.strip().strip('"').strip("'") or None
                print(f"  pasta definida: {args.jogo}")
            elif escolha == "5":
                return 0
            else:
                print("  Opção inválida.")
                continue
        except SystemExit as e:
            if e.code and not isinstance(e.code, int):
                print(f"\n{e.code}\n")
        except Exception as e:
            print(f"\nERRO: {e}\n")
            print("Se o jogo ficou estranho, escolha a opção 2 para desfazer.\n")
        try:
            input("\n  Pressione Enter para voltar ao menu...")
        except (EOFError, KeyboardInterrupt):
            return 0


def main():
    p = argparse.ArgumentParser(description="Tradução pt-BR de VtM: Reckoning of New York")
    p.add_argument("--jogo", help="pasta do jogo (se a busca automática falhar)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--restaurar", action="store_true", help="desfaz a tradução")
    g.add_argument("--verificar", action="store_true", help="mostra o estado atual")
    g.add_argument("--autoteste", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args()

    if CONGELADO and len(sys.argv) == 1:
        return _menu_interativo(args)

    if args.autoteste:
        return comando_autoteste(args)
    if args.restaurar:
        comando_restaurar(args)
    elif args.verificar:
        comando_verificar(args)
    else:
        comando_aplicar(args)
    return 0


if __name__ == "__main__":
    codigo = 0
    try:
        codigo = main()
    except SystemExit as e:
        if isinstance(e.code, str):
            print(f"\n{e.code}\n", file=sys.stderr)
            codigo = 1
        else:
            codigo = e.code or 0
    except Exception as e:
        print(f"\nERRO: {e}\n", file=sys.stderr)
        print(f"Se o jogo ficou estranho: {_como_desfazer()}", file=sys.stderr)
        codigo = 1
    finally:
        # sem isto a janela do console fecha na cara do usuário no Windows,
        # inclusive (e principalmente) quando deu erro
        if CONGELADO and len(sys.argv) > 1:
            try:
                input("\nPressione Enter para fechar...")
            except (EOFError, KeyboardInterrupt):
                pass
    sys.exit(codigo)
