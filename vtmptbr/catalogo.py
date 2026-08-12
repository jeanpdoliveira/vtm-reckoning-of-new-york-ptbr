"""Ajusta o catalogo do Addressables depois de mexer num bundle.

O catalog.json guarda, por bundle, um JSON com m_Crc e m_BundleSize. Se o CRC
nao bater, o Unity RECUSA carregar o bundle:

    CRC Mismatch. Provided ..., calculated ... from data.
    Will not load AssetBundle '...'

e o jogo trava numa tela preta depois da splash. Zerar o m_Crc desliga a
verificacao.

Detalhe que engana: esse JSON esta codificado em UTF-16LE dentro de um blob
base64 com prefixos de tamanho. Procurar "m_Crc" em ASCII nao acha nada e da a
falsa impressao de que nao existe verificacao. A troca aqui e feita com o
mesmo numero de bytes, para nao precisar mexer nos prefixos.
"""

import base64
import json
import re

RE_BLOCO = re.compile(r'\{"m_Hash":"([0-9a-f]{32})"[^{}]*\}')


def hash_do_bundle(nome_arquivo):
    """Extrai o hash de 32 hex do nome do bundle do Addressables."""
    m = re.search(r"([0-9a-f]{32})\.bundle$", str(nome_arquivo))
    return m.group(1) if m else None


def ajustar(caminho_catalogo, caminho_original, pedidos):
    """Zera o CRC e corrige o tamanho de VARIOS bundles, numa unica escrita.

    `pedidos` e uma lista de (hash_bundle, tamanho_novo).

    Le sempre de `caminho_original` (o backup), o que torna a operacao
    idempotente. Por isso os pedidos TEM de ser aplicados todos de uma vez:
    chamar esta funcao uma vez por bundle faria a segunda chamada partir do
    backup de novo e apagar o ajuste da primeira.

    Devolve quantos bundles foram efetivamente ajustados.
    """
    catalogo = json.loads(caminho_original.read_text(encoding="utf-8"))
    campo = catalogo.get("m_ExtraDataString")
    if not campo:
        return 0

    blob = base64.b64decode(campo)
    feitos = 0

    for hash_bundle, tamanho_novo in pedidos:
        txt = blob.decode("utf-16-le", errors="ignore")
        antigo = None
        for m in RE_BLOCO.finditer(txt):
            if m.group(1) == hash_bundle:
                antigo = m.group(0)
                break
        if antigo is None:
            continue

        m_crc = re.search(r'"m_Crc":\s*(\d+)', antigo)
        m_tam = re.search(r'"m_BundleSize":\s*(\d+)', antigo)
        if not m_crc or not m_tam:
            continue

        alvo_crc = m_crc.group(0)
        alvo_tam = m_tam.group(0)
        novo_crc = '"m_Crc":0'
        novo_tam = f'"m_BundleSize":{tamanho_novo}'

        # orcamento conjunto: o que sobra de zerar o CRC paga um tamanho maior.
        # Mantendo o comprimento total, os prefixos de tamanho do blob binario
        # continuam valendo e nao precisam ser reescritos.
        folga = (len(alvo_crc) + len(alvo_tam)) - (len(novo_crc) + len(novo_tam))
        if folga < 0:
            raise RuntimeError("sem espaco para reescrever m_Crc/m_BundleSize")

        novo = antigo.replace(alvo_crc, novo_crc + " " * folga, 1).replace(alvo_tam, novo_tam, 1)
        if len(novo) != len(antigo):
            raise RuntimeError(f"comprimento mudou: {len(antigo)} -> {len(novo)}")
        json.loads(novo)  # tem de continuar JSON valido para o Unity

        b_antigo = antigo.encode("utf-16-le")
        if blob.count(b_antigo) != 1:
            raise RuntimeError(f"bloco do bundle aparece {blob.count(b_antigo)} vezes")
        blob = blob.replace(b_antigo, novo.encode("utf-16-le"), 1)
        feitos += 1

    if not feitos:
        return 0
    if len(blob) != len(base64.b64decode(campo)):
        raise RuntimeError("o blob mudou de tamanho")

    catalogo["m_ExtraDataString"] = base64.b64encode(blob).decode("ascii")
    caminho_catalogo.write_text(json.dumps(catalogo, separators=(",", ":")), encoding="utf-8")
    return feitos


def conferir(caminho_catalogo, hash_bundle, tamanho_esperado):
    """Rele do disco e confirma que o ajuste pegou."""
    catalogo = json.loads(caminho_catalogo.read_text(encoding="utf-8"))
    txt = base64.b64decode(catalogo["m_ExtraDataString"]).decode("utf-16-le", errors="ignore")
    for m in RE_BLOCO.finditer(txt):
        if m.group(1) == hash_bundle:
            bloco = json.loads(m.group(0))
            return bloco.get("m_Crc") == 0 and bloco.get("m_BundleSize") == tamanho_esperado
    return False
