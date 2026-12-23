# Tradução em Português do Brasil
## Vampire: The Masquerade: Reckoning of New York

Deixa o jogo **inteiro em português do Brasil** — diálogos, menus, diário,
glossário e cartas. O idioma aparece no menu do próprio jogo, junto com o
inglês, e você troca quando quiser.

**11.141 falas e textos traduzidos.** Não é mod que fica rodando por cima do
jogo: a tradução entra no jogo e pronto.

> Tradução **não oficial**, feita por fãs, sem fins lucrativos. Você precisa
> ter o jogo. Veja o [aviso legal](AVISO-LEGAL.md).

> **Versão 1.1 (dezembro de 2026): a instalação no Windows foi corrigida.**
> Na versão 1.0 o programa parava com a mensagem
> `[WinError 5] Acesso negado` e não instalava a tradução. Se isso aconteceu
> com você, baixe a versão 1.1 e rode de novo. A versão 1.0 desfazia tudo
> sozinha quando dava esse erro, então o seu jogo não foi alterado e não é
> preciso fazer nada antes.

---

# Como instalar

## Você vai precisar de

- O jogo instalado (Steam, GOG ou Epic)
- 5 minutos

Não precisa instalar Python, nem programa nenhum. Não precisa saber mexer com
arquivos.

## Passo a passo

### 1. Baixe o arquivo

Vá em **[Releases](../../releases/latest)** (link também na coluna direita
desta página) e baixe o arquivo **`Traducao-ptBR-Windows.zip`** da versão
mais recente (**v1.1** ou mais nova). A v1.0 não funciona no Windows.

### 2. Extraia

Clique com o botão direito no arquivo baixado → **Extrair tudo** → **Extrair**.

> **Importante:** extraia mesmo. Não dê duplo clique no programa de dentro do
> zip sem extrair — o Windows abre o zip numa pasta temporária e as coisas dão
> errado depois.

### 3. Feche o jogo

Se o jogo estiver aberto, feche. O Windows não deixa modificar arquivo que
está em uso.

### 4. Abra o programa

Dentro da pasta que você extraiu, dê **duplo clique** em:

**`Traducao-ptBR-Reckoning-of-New-York.exe`**

Vai abrir uma janela preta com um menu. É normal, não é vírus.

### 5. Escolha a opção 1

Digite **`1`** e aperte **Enter**.

```
  1) Aplicar a tradução
  2) Desfazer e voltar ao original
  3) Ver o estado atual
  4) Indicar a pasta do jogo manualmente
  5) Sair
```

O programa procura o jogo sozinho, faz uma cópia de segurança dos arquivos
originais e aplica a tradução. Leva alguns segundos.

Quando terminar, aparece:

```
Tradução aplicada.
No jogo: Settings > Language > "Português (Brasil)"
```

### 6. Abra o jogo e troque o idioma

O jogo abre em inglês. No menu principal:

**Settings** → **Text** → **Language**: clique na seta da direita até aparecer
**Português (Brasil)**.

Na mesma hora os menus mudam para português (Configurações, Idioma, Novo jogo,
Continuar...). Volte ao menu e jogue. O jogo guarda a escolha, então só precisa
fazer isso uma vez.

---

# Se der algum problema

### "FALHOU no meio da instalação: [WinError 5] Acesso negado"

Você está usando a versão 1.0, que tinha esse defeito no Windows. Baixe a
versão mais recente em **[Releases](../../releases/latest)** e rode de novo.
Nada no seu jogo foi alterado pela tentativa anterior.

### "O Windows protegeu o computador" / tela azul do SmartScreen

Normal e esperado. Isso aparece para qualquer programa pequeno que não tenha
uma assinatura digital paga (que custa centenas de dólares por ano).

Clique em **Mais informações** → **Executar assim mesmo**.

Se preferir não confiar num programa pronto — o que é uma atitude sensata —
use o [modo avançado](#modo-avançado-rodando-pelo-código-fonte) mais abaixo,
onde todo o código está visível e você mesmo executa.

### O antivírus bloqueou

Alguns antivírus desconfiam de programas feitos com PyInstaller (a ferramenta
que empacota o programa). É falso positivo. Libere o arquivo no seu antivírus
ou use o modo avançado.

### "Não consigo escrever nestes arquivos"

O jogo está aberto. Feche o jogo **e** a janela da Steam, e tente de novo.
Nada foi alterado.

### "Não encontrei a instalação do jogo automaticamente"

Escolha a opção **4** no menu e cole o caminho da pasta do jogo.

É a pasta que contém o arquivo `VtM Reckoning of New York.exe`. Para achar na
Steam: **botão direito no jogo** → **Gerenciar** → **Explorar arquivos locais**.
Aí copie o endereço da barra de cima do Explorer.

Costuma ser algo assim:

```
C:\Program Files (x86)\Steam\steamapps\common\Vampire The Masquerade - Reckoning of New York
```

### O jogo abriu, mas continua em inglês

Você precisa trocar o idioma dentro do jogo: **Settings** → **Language** →
**Português (Brasil)**. A tradução ocupa o lugar do francês, então se aparecer
"French" na lista em vez de "Português (Brasil)", a instalação não pegou —
rode o programa de novo e escolha a opção 3 para ver o estado.

### O jogo trava numa tela preta depois da abertura

Desfaça a tradução (opção 2) e me avise abrindo uma
[issue](../../issues). Isso não deveria acontecer, e o log do jogo diz o
motivo exato.

### Quero voltar tudo como estava

Abra o programa e escolha a opção **2) Desfazer e voltar ao original**. Os
arquivos voltam exatamente como eram.

Se por algum motivo isso não funcionar, a Steam resolve:
**botão direito no jogo** → **Propriedades** → **Arquivos instalados** →
**Verificar integridade dos arquivos**. Ela baixa de novo o que estiver
diferente.

### O jogo atualizou e voltou pro inglês

Uma atualização substitui os arquivos do jogo, e a tradução vai junto. É só
rodar o programa de novo e escolher a opção 1.

---

# Perguntas comuns

**Isso é vírus?**
Não. Todo o código está aqui no repositório, aberto para leitura. Se quiser
não depender do programa pronto, use o modo avançado abaixo e rode o
código-fonte.

**Preciso ter o jogo?**
Sim. Este repositório **não contém o jogo**, nem parte dele. Só o texto
traduzido e o programa que aplica na sua cópia.

**Funciona em jogo pirata?**
Não é o objetivo, e não dou suporte.

**Vai quebrar meus saves?**
Não. A tradução mexe só nos textos exibidos.

**Funciona no Steam Deck / Linux?**
Sim, pelo modo avançado. O `.exe` é só para Windows, mas o programa em Python
roda nos três sistemas.

**Perco as conquistas?**
Não. As conquistas são controladas pela Steam, e a tradução não toca nisso.

**Posso jogar em inglês de novo sem desinstalar?**
Pode. É só trocar o idioma no menu do jogo.

---

# Modo avançado (rodando pelo código-fonte)

Funciona em **Windows, Linux e Mac**. Precisa de
[Python 3.9 ou mais novo](https://www.python.org/downloads/) — no Windows,
marque **"Add Python to PATH"** na instalação.

Baixe o repositório em **Code → Download ZIP**, extraia, e:

**Windows:** duplo clique em `Aplicar-Traducao.bat`

**Qualquer sistema, pelo terminal:**

```bash
pip install -r requirements.txt

python aplicar.py               # aplica a tradução
python aplicar.py --restaurar   # desfaz
python aplicar.py --verificar   # mostra o estado atual
```

Se a busca automática falhar, indique a pasta:

```bash
python aplicar.py --jogo "C:\Program Files (x86)\Steam\steamapps\common\Vampire The Masquerade - Reckoning of New York"
```

---

# Como funciona por dentro

Para quem tem curiosidade ou quer adaptar para outro jogo.

O jogo usa o sistema de localização **I2 Localization** e já vinha com dois
idiomas: inglês e francês. A tradução ocupa o espaço do francês e renomeia o
rótulo no menu para "Português (Brasil)". O inglês continua intacto ao lado.

Três detalhes que custaram caro para descobrir:

1. **O texto do jogo está em duas cópias** — uma em `data.unity3d` e outra num
   bundle do Addressables. A que o jogo lê de verdade é a do `data.unity3d`.
   Traduzir só uma faz o jogo abrir normal, mostrar o idioma no menu e
   continuar exibindo o texto antigo, **sem nenhum erro no log**.

2. **O `catalog.json` guarda a soma de verificação (CRC) do bundle.** Alterar
   o bundle sem ajustar o catálogo faz o Unity recusar carregá-lo, e o jogo
   trava numa tela preta depois da abertura. Esse campo está em JSON
   codificado em UTF-16 dentro de um bloco base64 — procurá-lo como texto
   comum não encontra nada e dá a falsa impressão de que não existe
   verificação.

3. **Nada é identificado por caminho fixo.** O texto é encontrado por conteúdo
   e as traduções são casadas por nome do termo. Assim o programa funciona nas
   diferentes lojas e **recusa educadamente** uma versão que não reconheça, em
   vez de corromper a instalação.

4. **No Windows, arquivo aberto não pode ser substituído.** A versão 1.0 abria
   os arquivos do jogo pelo caminho, e eles continuavam abertos na hora de
   gravar a versão traduzida por cima. O Linux aceita isso; o Windows recusa
   com "Acesso negado". Desde a 1.1 o programa lê cada arquivo inteiro para a
   memória e não deixa nenhum aberto. O teste em `tests/` simula a regra do
   Windows em qualquer sistema e roda no GitHub antes de cada `.exe` ser
   gerado.

Antes de escrever qualquer coisa, o programa lê e valida tudo e monta o
resultado na memória. Se algo falhar no meio da gravação, os arquivos já
escritos voltam ao original automaticamente. O backup fica em
`traducao-ptBR-backup/`, dentro da pasta do jogo.

---

# Sobre a tradução

Traduzida do inglês, usando a **tradução francesa oficial que acompanha o jogo
como segunda referência**. Onde o inglês é ambíguo — ironia, gíria, gênero de
quem fala, tratamento formal — o francês mostra a leitura que um tradutor
humano com acesso ao contexto escolheu, e o português segue a mesma decisão.

**Terminologia:** segue a tradução consagrada de *Vampiro: A Máscara* em
português. Máscara, Semelhantes, Abraço, carniçal, Anarquistas, Primogênito,
Cão de Caça, Laço de Sangue. Nomes de clã ficam no original — Ravnos, Ventrue,
Toreador, Brujah, Nosferatu, Tremere, Gangrel, Lasombra, Caitiff — assim como
Camarilla, Elysium, Sabbat, Diablerie e Auspex.

Essas decisões não foram no chute: saíram da comparação dos 10.312 pares
inglês↔francês do próprio jogo. Quando o tradutor francês manteve um termo
intacto, o português mantém também.

**Tom:** português brasileiro corrente, tratamento "você", palavrão com o mesmo
peso do original. O jogo é adulto e não foi suavizado.

---

# Achou um erro de tradução?

Abra uma [issue](../../issues) com:

- o texto em português que apareceu errado
- onde apareceu (menu, diálogo, glossário, diário)
- print da tela, se possível

Correções são muito bem-vindas. O texto todo está em `dados/traducoes.json`,
num formato simples de `nome do termo` → `texto em português`.

---

# Limitações conhecidas

- Testado no Windows 11 com a versão da Steam (atualização de dezembro de
  2026). GOG e Epic devem funcionar, mas ainda não foram testados. Se você usar
  uma dessas, conte como foi numa issue.
- Em Configurações, o texto "Velocidade do avanço automático" é comprido e
  encosta na barra ao lado. É só visual, não atrapalha.
- Não altera texto que esteja desenhado dentro de imagem.
- Uma atualização do jogo desfaz a tradução; basta reaplicar.

---

# Versões

- **v1.1 (dezembro de 2026):** corrige a instalação no Windows. A 1.0 parava
  com "[WinError 5] Acesso negado" em todo computador com Windows. Mesmo texto
  traduzido da 1.0 (11.141 termos). Entrou um teste automático que pega esse
  erro antes de gerar o `.exe`.
- **v1.0 (agosto de 2026):** primeira versão. Funciona pelo modo avançado no
  Linux e no Steam Deck, mas o `.exe` não instala no Windows.

---

# Licença e créditos

O **programa** está sob licença MIT (veja [LICENSE](LICENSE)).
O **texto traduzido** não está — é obra derivada do roteiro original.

Leia o [AVISO-LEGAL.md](AVISO-LEGAL.md) antes de redistribuir ou modificar.

*Vampire: The Masquerade: Reckoning of New York* é da **Draw Distance**.
*Vampire: The Masquerade* e *World of Darkness* são marcas da **Paradox
Interactive AB**. Este projeto não é afiliado, patrocinado nem endossado por
nenhuma das duas, e sai do ar se qualquer uma delas pedir.
