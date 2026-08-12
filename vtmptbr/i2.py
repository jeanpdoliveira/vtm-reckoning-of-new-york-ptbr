"""Leitura e reescrita do asset I2Languages (I2 Localization / Unity).

Serializacao Unity padrao: little-endian, strings com prefixo int32 de
comprimento e alinhamento a 4 bytes.

    [0:56]   prefixo (m_GameObject PPtr, m_Enabled, m_Script PPtr,
                      m_Name="I2Languages", 2 ints)
    @56      int32    quantidade de termos
    @60      TermData[]:
                 string         Term
                 int32          TermType
                 int32 + str[]  Languages
                 int32 + byte[] Flags (alinhado)
                 string         Description
    ...      cauda: mLanguages e configuracoes (tratada como opaca)
"""

import struct

PREFIXO = 56
NOME_ASSET = b"\x0b\x00\x00\x00I2Languages"
DESLOC_NOME = 28


class Leitor:
    def __init__(self, buf, pos=0):
        self.b = buf
        self.p = pos

    def i32(self):
        v = struct.unpack_from("<i", self.b, self.p)[0]
        self.p += 4
        return v

    def alinhar(self):
        self.p += (-self.p) % 4

    def bytes(self, n):
        v = self.b[self.p:self.p + n]
        self.p += n
        return v

    def string(self):
        n = self.i32()
        if n < 0 or self.p + n > len(self.b):
            raise ValueError(f"comprimento de string invalido ({n}) em @{self.p}")
        v = self.b[self.p:self.p + n]
        self.p += n
        self.alinhar()
        return v.decode("utf-8")


class Escritor:
    def __init__(self):
        self.partes = []
        self.n = 0

    def _put(self, data):
        self.partes.append(data)
        self.n += len(data)

    def i32(self, v):
        self._put(struct.pack("<i", v))

    def alinhar(self):
        pad = (-self.n) % 4
        if pad:
            self._put(b"\0" * pad)

    def bytes(self, data):
        self._put(data)

    def string(self, s):
        d = s.encode("utf-8")
        self.i32(len(d))
        self._put(d)
        self.alinhar()

    def resultado(self):
        return b"".join(self.partes)


def eh_i2languages(raw):
    """Reconhece o asset pelo m_Name, sem depender de path_id."""
    return raw[DESLOC_NOME:DESLOC_NOME + len(NOME_ASSET)] == NOME_ASSET


def parse(raw):
    r = Leitor(raw, PREFIXO)
    total = r.i32()
    termos = []
    for _ in range(total):
        termo = r.string()
        tipo = r.i32()
        n = r.i32()
        idiomas = [r.string() for _ in range(n)]
        nf = r.i32()
        flags = r.bytes(nf)
        r.alinhar()
        descricao = r.string()
        termos.append({
            "termo": termo, "tipo": tipo, "idiomas": idiomas,
            "flags": flags, "descricao": descricao,
        })
    return {"prefixo": raw[:PREFIXO], "termos": termos, "cauda": raw[r.p:]}


def serialize(dados):
    w = Escritor()
    w.bytes(dados["prefixo"])
    w.i32(len(dados["termos"]))
    for t in dados["termos"]:
        w.string(t["termo"])
        w.i32(t["tipo"])
        w.i32(len(t["idiomas"]))
        for s in t["idiomas"]:
            w.string(s)
        w.i32(len(t["flags"]))
        w.bytes(t["flags"])
        w.alinhar()
        w.string(t["descricao"])
    w.bytes(dados["cauda"])
    return w.resultado()


def substituir_na_cauda(cauda, antigo, novo):
    """Troca uma string com prefixo de comprimento dentro da cauda opaca."""
    a = antigo.encode("utf-8")
    alvo = struct.pack("<i", len(a)) + a
    alvo += b"\0" * ((-len(alvo)) % 4)
    i = cauda.find(alvo)
    if i < 0:
        raise ValueError(f"{antigo!r} nao encontrado na cauda")
    if cauda.find(alvo, i + 1) >= 0:
        raise ValueError(f"{antigo!r} aparece mais de uma vez na cauda")
    n = novo.encode("utf-8")
    troca = struct.pack("<i", len(n)) + n
    troca += b"\0" * ((-len(troca)) % 4)
    return cauda[:i] + troca + cauda[i + len(alvo):]
