"""Regressão da v1.0: no Windows a instalação falhava sempre com
"[WinError 5] Acesso negado" ao gravar o data.unity3d.

Causa: UnityPy.load(caminho) deixa o arquivo do jogo aberto, e o Windows não
deixa substituir (os.replace) um arquivo que ainda está aberto. O Linux deixa,
por isso o erro só aparecia no Windows.

O teste não precisa do jogo: troca o UnityPy por um falso que, como o de
verdade, segura o arquivo aberto quando recebe um caminho, e troca o
os.replace por um que recusa substituir arquivo aberto, como o Windows faz.
Assim o erro aparece em qualquer sistema.
"""

import argparse
import json
import os
import sys
import types
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import aplicar  # noqa: E402
from vtmptbr import i2  # noqa: E402

ABERTOS = []  # arquivos que o UnityPy falso deixou abertos


def _texto_falso():
    """Monta um I2Languages mínimo, com inglês e francês, igual ao do jogo."""
    prefixo = bytearray(i2.PREFIXO)
    prefixo[i2.DESLOC_NOME:i2.DESLOC_NOME + len(i2.NOME_ASSET)] = i2.NOME_ASSET
    trad = json.loads((RAIZ / "dados" / "traducoes.json").read_text(encoding="utf-8"))
    termo = next(iter(trad))
    cauda = i2.Escritor()
    cauda.string("English")
    cauda.string("French")
    dados = {
        "prefixo": bytes(prefixo),
        "termos": [
            {"termo": aplicar.TERMO_ROTULO, "tipo": 0, "idiomas": ["French", "Français"],
             "flags": b"\0\0", "descricao": ""},
            {"termo": termo, "tipo": 0, "idiomas": ["Hello", "Bonjour"],
             "flags": b"\0\0", "descricao": ""},
        ],
        "cauda": cauda.resultado(),
    }
    return i2.serialize(dados), trad[termo]


class _Obj:
    def __init__(self, raw):
        self.type = types.SimpleNamespace(name="MonoBehaviour")
        self.path_id = 1
        self._raw = raw

    def get_raw_data(self):
        return self._raw

    def set_raw_data(self, raw):
        self._raw = raw


class _Env:
    def __init__(self, raw):
        self.objects = [_Obj(raw)]
        self.file = types.SimpleNamespace(save=self._save)

    def _save(self, packer=None):
        return b"BUNDLE-TRADUZIDO" + self.objects[0].get_raw_data()


def _unitypy_falso(raw):
    def load(fonte):
        if isinstance(fonte, (str, os.PathLike)):
            # o UnityPy de verdade guarda o arquivo aberto até o coletor de lixo
            ABERTOS.append((Path(fonte).resolve(), open(fonte, "rb")))
        return _Env(raw)
    return types.SimpleNamespace(load=load, __version__="falso")


def _replace_do_windows(original):
    def replace(src, dst):
        alvo = Path(dst).resolve()
        if any(p == alvo and not h.closed for p, h in ABERTOS):
            raise PermissionError(13, "Acesso negado (arquivo aberto, como no Windows)", str(dst))
        return original(src, dst)
    return replace


@pytest.fixture
def jogo(tmp_path, monkeypatch):
    raw, pt = _texto_falso()
    raiz = tmp_path / "Vampire The Masquerade - Reckoning of New York"
    dados = raiz / "VtM Reckoning of New York_Data"
    dados.mkdir(parents=True)
    (dados / "data.unity3d").write_bytes(b"ORIGINAL")
    (raiz / "VtM Reckoning of New York.exe").write_bytes(b"")

    monkeypatch.setitem(sys.modules, "UnityPy", _unitypy_falso(raw))
    monkeypatch.setattr(aplicar.os, "replace", _replace_do_windows(os.replace))
    yield raiz, dados, pt
    for _, h in ABERTOS:
        h.close()
    ABERTOS.clear()


def test_aplicar_grava_mesmo_com_regra_do_windows(jogo, capsys):
    raiz, dados, pt = jogo
    aplicar.comando_aplicar(argparse.Namespace(jogo=str(raiz)))

    gravado = (dados / "data.unity3d").read_bytes()
    assert gravado.startswith(b"BUNDLE-TRADUZIDO")
    assert pt.encode("utf-8") in gravado
    assert "Português (Brasil)".encode("utf-8") in gravado
    backup = raiz / aplicar.NOME_BACKUP / "arquivos" / "data.unity3d"
    assert backup.read_bytes() == b"ORIGINAL"
    assert "Tradução aplicada." in capsys.readouterr().out


def test_nenhum_arquivo_do_jogo_fica_aberto(jogo):
    raiz, _, _ = jogo
    aplicar.comando_aplicar(argparse.Namespace(jogo=str(raiz)))
    aplicar.comando_verificar(argparse.Namespace(jogo=str(raiz)))
    assert ABERTOS == [], f"arquivos deixados abertos: {[str(p) for p, _ in ABERTOS]}"
