# Como rodar os protótipos

*English version: [HOW-TO-RUN.md](HOW-TO-RUN.md).*

Este guia é para quem quer reproduzir no próprio computador os números dos seis protótipos e nunca
usou um terminal, ou ainda não tem nada instalado. Ele vai da instalação até o resultado e diz o que
deve aparecer na tela em cada passo. O que cada protótipo calcula e o que os resultados querem dizer
está no guia de cada um (os links estão na tabela); aqui está só como rodar.

| Protótipo | O que faz | O que precisa | Quanto tempo |
|---|---|---|---|
| [closure-br](closure-br/GUIA.md) | testa, com os dados do IBGE de 2015, se as contas do Cibcom fecham | Python e numpy; internet para baixar menos de 1 MB | segundos |
| [equilibrium-cost](equilibrium-cost/GUIA.md) | simula a regra que ajusta o custo dos produtos quando falta mercadoria | Python e numpy | uns três minutos |
| [plan-br](plan-br/GUIA.md) | roda o plano de produção com 69 bens ligados por um orçamento em vales, sobre a estrutura de 2015 | Python e numpy; os dados do closure-br | uns dois minutos |
| [convergence-br](convergence-br/GUIA.md) | testa quando o ajuste da produção se estabiliza com limites de trabalho, insumos e capacidade | Python, NumPy e SciPy. A base reduzida já vem no repositório | segundos para um caso, minutos para a grade |
| [investimentos](investimentos/GUIA.md) | decide quando construir, adiar ou desmontar uma ferrovia e confere previsões e entregas | só Python, sem downloads de dados | segundos |
| [labval-gpu](labval-gpu/GUIA.md) | mede o programa de Paul Cockshott e refaz os cálculos numa placa de vídeo | placa NVIDIA, Rust, Java, muito espaço em disco | segundos para um teste curto, horas para tudo |

Os passos foram testados no Windows 11, e os tempos foram medidos num computador de mesa com 12
núcleos; num notebook podem ser algumas vezes maiores.

## 1. O que instalar antes (uma vez só, vale para todos)

### 1.1 Git e Git Bash

O Git baixa o código do projeto. Junto com ele vem o Git Bash, a janela onde se digitam os comandos
deste guia.

1. Baixe o instalador em <https://git-scm.com/download/win> e rode. As opções que já vêm marcadas
   servem: é só ir em Next até o fim.
2. Abra o Git Bash pelo menu Iniciar (digite "Git Bash"). Aparece uma janela com um `$` e um cursor
   piscando. Esse é o terminal.

Como usar o terminal:

- Digite ou cole um comando e aperte Enter. Para colar, clique com o botão direito na janela e
  escolha Paste, ou aperte Shift+Insert.
- Quando um bloco tem vários comandos, rode um por vez, na ordem. Um comando terminou quando o `$`
  aparece de novo numa linha nova; enquanto ele trabalha, a janela pode ficar parada, sem mostrar
  nada.
- Nos blocos de comandos deste guia, o que vem depois de um `#` é um comentário. Pode copiar junto:
  o terminal ignora.
- `~` é a sua pasta de usuário (`C:\Users\<seu nome>`). O Git Bash abre nela.
- `explorer .` abre no Explorador de Arquivos do Windows a pasta onde o terminal está (o ponto quer
  dizer "aqui"). É o jeito mais fácil de achar os resultados depois.

### 1.2 Python

1. Abra <https://www.python.org/downloads/windows/>. A página lista as versões do Python, da mais
   nova para a mais velha. Procure a mais nova que tenha o link "Windows installer (64-bit)" e
   baixe esse arquivo. (A página também oferece o "Python install manager", outro jeito de instalar;
   este guia descreve só o "Windows installer".)
2. Rode o arquivo baixado. **Na primeira tela, lá embaixo, marque a caixa que fala do PATH** (nas
   versões recentes, "Add python.exe to PATH") antes de clicar em "Install Now". Essa caixa vem
   desmarcada, e sem ela o terminal não encontra o Python. (O PATH é a lista de pastas onde o
   terminal procura programas.)
3. Quando a instalação terminar, feche o Git Bash e abra de novo. Ele só enxerga os programas
   instalados antes de ser aberto.
4. Confira:

   ```bash
   python --version
   ```

   Deve aparecer `Python 3.` e o resto do número da versão. Os protótipos foram testados nas
   versões 3.12, 3.13, 3.14 e 3.15. Se aparecer outra coisa, veja a
   [seção 5](#5-quando-algo-dá-errado).

### 1.3 numpy

O numpy é uma biblioteca de contas com tabelas de números que os protótipos usam. Instale com:

```bash
python -m pip install numpy
```

A última linha deve começar com `Successfully installed numpy`, ou com `Requirement already
satisfied` se ele já estava instalado.

### 1.4 O código

```bash
cd ~                                                      # vai para a sua pasta de usuário
git clone https://github.com/aurora-humanista/cibcom.git  # baixa o projeto para a pasta cibcom
```

O Git mostra algumas linhas de progresso e termina sem mensagem de erro. O projeto fica em
`C:\Users\<seu nome>\cibcom`, e os protótipos em `cibcom/prototipos`. Para baixar depois as mudanças
que forem publicadas, rode `git pull` dentro da pasta `cibcom`.

## 2. closure-br

```bash
cd ~/cibcom/prototipos/closure-br            # entra na pasta do protótipo
python scripts/fetch.py                      # baixa os dados do IBGE para a pasta data/
python -m unittest discover -s tests -t .    # roda os testes
python scripts/run.py                        # faz as contas e escreve as tabelas em results/
```

**`fetch.py`** baixa quatro arquivos do site do IBGE, menos de 1 MB ao todo, em poucos segundos. Os
dados não vêm junto com o código: são baixados direto da fonte. Ele escreve uma linha por arquivo,
como esta:

```
mip2015_67.ods: 823,639 bytes from https://ftp.ibge.gov.br/Contas_Nacionais/...
```

Se você rodar de novo, ele diz `already present` para cada arquivo e não baixa outra vez.

**Os testes** levam poucos segundos, e a última linha deve ser `OK`. Se você rodar os testes antes
de baixar os dados, aparece `OK (skipped=` e um número: os testes que precisam dos dados são pulados.

**`run.py`** leva cerca de um segundo e termina com uma linha que começa com `wrote` e lista os três
arquivos que escreveu, todos na pasta `results`:

- `structure.md`: a estrutura do trabalho no Brasil de 2015;
- `closure.md`: as tabelas principais e os cenários (o que elas querem dizer está na seção 6 do
  [guia](closure-br/GUIA.md));
- `closure.csv`: todos os números, para abrir numa planilha.

Para ver os arquivos, rode `explorer .` e abra a pasta `results`. Os arquivos `.md` são texto: abrem
no Bloco de Notas, e no GitHub aparecem formatados.

**Para conferir que você reproduziu os números**, rode `git status`. Se a resposta terminar com
`nothing to commit, working tree clean`, as tabelas que você gerou são idênticas às do repositório.
Se ela listar arquivos de `results/` como `modified`, algum número mudou. Isso só deve acontecer se o
IBGE tiver revisado algum dos quatro arquivos depois de novembro de 2026, quando os passos foram
testados pela última vez.

## 3. equilibrium-cost

```bash
cd ~/cibcom/prototipos/equilibrium-cost      # entra na pasta do protótipo
python -m unittest discover -s tests -t .    # roda os testes (cerca de dois minutos)
python scripts/run.py                        # roda as simulações (cerca de um minuto)
```

Aqui não há nada para baixar, e o resultado é sempre o mesmo, até o último dígito.

**Os testes** demoram mais que os do closure-br porque um deles roda todas as simulações. A última
linha deve ser `OK`.

**`run.py`** termina com uma linha que começa com `wrote` e acaba em `and 6 charts`. Ele escreve na
pasta `results`:

- `summary.md`: as tabelas que o [guia](equilibrium-cost/GUIA.md) e o
  [RESULTS.md](equilibrium-cost/RESULTS.md) comentam;
- `runs.csv`: uma linha por simulação, para abrir numa planilha;
- `proposed_sensitivity.csv`: os testes de sensibilidade da fila parcial;
- `classes.csv`: as simulações dos tipos de produto e do replanejamento semestral;
- `charts/`: os gráficos, cada um em versão clara e escura. Para abrir um, arraste o arquivo `.svg`
  para uma janela do navegador.

Para ver os arquivos, rode `explorer .` e abra a pasta `results`.

**Para conferir**, rode `git status`, como no closure-br: `nothing to commit, working tree clean`
quer dizer que tudo saiu idêntico ao repositório.

### 3.1 plan-br

O plan-br usa os dados e as contas do closure-br para testar duas políticas de estoque
do equilibrium-cost. Para testar a regra de produção do projeto, veja o
[convergence-br](convergence-br/GUIA.md). Para rodar o plan-br, execute primeiro
o `fetch.py` do closure-br (seção 2). Em seguida, rode

```bash
cd ~/cibcom/prototipos/plan-br               # entra na pasta do protótipo
python -m unittest discover -s tests -t .    # roda os testes (cerca de meio minuto)
python scripts/run.py                        # roda as 288 economias (cerca de um minuto)
```

**Os testes** que precisam dos dados são pulados se eles não estiverem lá; a última linha deve ser `OK`.

**`run.py`** termina com uma linha que começa com `wrote` e diz quantas economias rodou. Ele escreve na
pasta `results`:

- `summary.md`: as tabelas que o [guia](plan-br/GUIA.md) e o [RESULTS.md](plan-br/RESULTS.md) comentam;
- `economies.csv`: uma linha por economia, para abrir numa planilha;
- `goods_detail.csv`: os 69 bens, um por linha, em quatro economias;
- `charts/`: o gráfico do d, em versão clara e escura.

**Para conferir**, rode `git status`, como nos outros: `nothing to commit, working tree clean` quer dizer
que tudo saiu idêntico ao repositório.

### 3.2 convergence-br

Para explorar os resultados, abra [painel.html](convergence-br/results/painel.html) no navegador
a partir da cópia local. O painel funciona sem internet.

Para refazer os cálculos, use o Python 3.12 em um ambiente virtual. No Git Bash do Windows, rode

```bash
cd ~/cibcom/prototipos/convergence-br
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m unittest discover -s tests -t .
.venv/Scripts/python scripts/run.py --suite custom --scenario combined --rule curves
```

No Linux e no macOS, troque `.venv/Scripts/python` por `.venv/bin/python`. A última linha
gera os CSVs do caso em `scratch/custom/`. O [guia](convergence-br/GUIA.md) explica como
refazer a grade completa e o painel. Os testes que leem as planilhas originais do IBGE são
pulados se os arquivos do closure-br estiverem ausentes.

### 3.3 investimentos

Abra o [painel da ferrovia](investimentos/results/painel.html) no navegador. Ele funciona sem internet. Para repetir a simulação e os testes, use Python 3.12 na pasta do protótipo.

```powershell
cd ~/cibcom/prototipos/investimentos
py -3.12 scripts/run.py
py -3.12 -m unittest discover -s tests -t .
```

O primeiro comando de Python refaz o painel, o resumo e os arquivos CSV em `results/`. Para gravar em outra pasta, acrescente `--out scratch/reproducao` ao comando. Veja o [guia](investimentos/GUIA.md) para interpretar as colunas.

## 4. labval-gpu (opcional e pesado)

Este protótipo é bem mais exigente que os anteriores. Ele precisa de:

- uma placa de vídeo NVIDIA. As medições do [RESULTS.md](labval-gpu/RESULTS.md) foram feitas numa
  RTX 3080 com 10 GB. O passo 1 da seção 4.1 mostra como conferir a sua;
- espaço livre em disco: uns 12 GB para a rodada completa, ou 20 GB com a opção `large` (seção 4.4),
  porque as economias de teste maiores ocupam muito espaço. O teste curto usa pouco. Para ver o
  espaço livre, abra "Este Computador" no Explorador de Arquivos;
- 32 GB de memória RAM para a rodada completa, porque algumas verificações em Java pedem até 24 GB.
  O teste curto roda com muito menos. Para ver quanto o seu computador tem, abra Configurações >
  Sistema > Sobre;
- internet na primeira compilação, que baixa cerca de 200 MB.

### 4.1 Instalar

1. **Driver da NVIDIA.** No Git Bash, rode `nvidia-smi`. Ele deve mostrar uma tabela com o nome da
   placa e a versão do driver. Se der `command not found`, instale o driver mais recente pelo site
   da NVIDIA (<https://www.nvidia.com/Download/index.aspx>).
2. **Rust**, a linguagem do programa que manda o trabalho para a placa. Baixe o `rustup-init.exe`
   (64 bits) em <https://rustup.rs> e rode-o pelo Git Bash com estas opções, exatamente assim:

   ```bash
   cd ~/Downloads
   ./rustup-init.exe -y --default-host x86_64-pc-windows-gnu --profile minimal
   ```

   A opção `x86_64-pc-windows-gnu` dispensa instalar o Visual Studio. Confira com
   `~/.cargo/bin/cargo --version`, que deve responder `cargo 1.` e o resto da versão.
3. **Java**, versão 17 ou mais nova. Precisa ser o JDK (o kit de desenvolvimento, que traz o
   compilador `javac`), não só o JRE. Uma opção gratuita é o Eclipse Temurin, em
   <https://adoptium.net>. Feche e abra o Git Bash, e confira: `java -version` deve mostrar a
   versão (17 ou mais), e `javac -version` deve responder sem `command not found`.
4. **Python e numpy** já estão instalados desde a seção 1.

### 4.2 Compilar

```bash
cd ~/cibcom/prototipos/labval-gpu
bash scripts/build.sh
```

Na primeira vez, ele baixa o compilador da NVIDIA que prepara o código para a placa (cerca de
180 MB), as bibliotecas do Rust e o programa original de Cockshott, do GitHub, e depois compila
tudo. Isso leva alguns minutos, conforme a internet. A última linha começa com `ok:`. Nas vezes
seguintes leva segundos.

### 4.3 Um teste curto

```bash
bash scripts/check.sh E5 512
```

Ele cria uma economia de teste com 512 setores, roda nela o laço de Cockshott (numa cópia em Java)
e a versão para a placa, e compara as 11 passadas, uma por uma. Leva poucos segundos. A última linha
deve ser parecida com esta:

```
E5 n=512 PASS (max=3.843e-15, limit=1e-11)
```

`PASS` quer dizer que as duas versões concordam: a maior diferença relativa entre elas (`max`) ficou
abaixo do limite (`limit`, que aqui é uma parte em cem bilhões). O que cada verificação confere está
na seção 7 do [guia](labval-gpu/GUIA.md).

### 4.4 A rodada completa

```bash
bash scripts/run-all.sh
```

Leva cerca de uma hora na máquina usada no RESULTS.md, e mais numa máquina mais lenta. Deixe a janela do Git Bash aberta até o fim e impeça o computador de suspender
(Configurações > Sistema > Energia, ou Energia e bateria): se a janela for fechada ou o computador
dormir, a rodada para no meio.

Ele recompila, refaz as verificações (em `results/checks.txt`), mede os tempos
(`results/measurements.txt`) e reescreve as tabelas (`results/tables.md`) e os gráficos. As poucas
verificações que ele não refaz (algumas com 10 milhões de setores, e a dos 12 núcleos com 16.384)
ficam como estavam.

A última linha conta primeiro as verificações desta rodada: quantas passaram (`PASS`), quantas
falharam (`FAIL`) e quantas não imprimiram nada (`NOT-RUN`, por exemplo porque não deu para gerar a
economia que a verificação usa). São essas que importam. Depois ela conta as linhas antigas mantidas
(`earlier lines kept`), e quantas delas são um `FAIL` ou `NOT-RUN` que sobrou de uma rodada anterior:
na máquina usada no RESULTS.md, as linhas do E4 para o H com 10 milhões de setores são `NOT-RUN`,
porque o Java ficou sem memória ao calcular o H. Por último, ela conta as linhas antigas que
caíram (`dropped`) porque o script não roda mais a verificação delas, o que normalmente dá 0. Logo
acima da última linha vêm as linhas do `results/checks.txt` que não são `PASS`, e as que caíram.
Cada uma começa com a verificação e o tamanho; uma linha `NOT-RUN` traz o comando que mostra por
que ela não imprimiu nada, e o que fazer com um `FAIL (max=a-step-exited-with-` está na tabela da
seção 5. Se a última linha contiver `tables.py failed` ou `charts.py failed`, as tabelas ou alguns
gráficos ainda são de uma rodada anterior, e a mensagem um pouco acima diz por quê.

Num computador diferente do usado no RESULTS.md (Ryzen 9 5900X, 32 GB, RTX 3080), espere isto:

- As verificações devem dar `PASS`, com os números entre parênteses um pouco diferentes. Duas
  dependem da placa. A `memory` espera que a placa não tenha memória para uma economia de 40 mil
  setores, que pede uns 26 GB, e por isso falha numa placa com mais memória que isso. A
  `sparse-perf` exige no máximo 5 milissegundos por passada, e pode falhar numa placa mais lenta.
- Os tempos serão outros, então as tabelas e os gráficos mudam. Cada tempo medido de novo substitui
  o antigo; só os de 10 milhões de setores continuam sendo os da máquina original (com a opção
  `large`, abaixo, só os da CPU). Por isso a conferência dos números dos documentos, que roda no fim,
  vai dar `FAIL`: aparecem várias linhas dizendo quais números mudaram, e depois uma linha que começa
  com `docs`. Os documentos citam os tempos da máquina original, então isso é o esperado.

`bash scripts/run-all.sh large` faz tudo isso e mais as verificações e as medições da GPU com 10
milhões de setores. Leva um pouco mais de tempo e precisa dos 20 GB de disco.

Para voltar aos resultados do repositório, rode `git restore results`.

## 5. Quando algo dá errado

| O que aparece | O que quer dizer | O que fazer |
|---|---|---|
| `python: command not found`, ou uma mensagem sugerindo instalar o Python pela Microsoft Store | o terminal não encontra o Python | desinstale o Python (Configurações > Aplicativos > Aplicativos instalados), instale de novo marcando a caixa do PATH (seção 1.2), e feche e abra o Git Bash. Se a mensagem da Store continuar, procure "aliases de execução de aplicativo" nas Configurações do Windows e desligue `python.exe` e `python3.exe` |
| `ModuleNotFoundError: No module named 'numpy'` | o numpy não está instalado para esse Python | `python -m pip install numpy` |
| `can't open file` ... `No such file or directory` | o terminal está na pasta errada | `cd ~/cibcom/prototipos/` e o nome do protótipo; `pwd` mostra em que pasta você está |
| o `run.py` do closure-br responde com uma linha que começa com `missing` | os dados do IBGE não foram baixados | `python scripts/fetch.py` |
| o `fetch.py` termina com um erro de conexão ou com `bad download` | sem internet, ou o site do IBGE fora do ar | tente de novo mais tarde; os arquivos já baixados ficam |
| os testes terminam com `FAILED` | os números não foram reproduzidos: algum resultado saiu diferente do esperado | a mensagem acima dessa linha diz qual teste falhou e qual número saiu diferente. Copie tudo e abra uma "issue" (um aviso de problema) em <https://github.com/aurora-humanista/cibcom/issues>, colando a mensagem e dizendo qual versão do Python você usou |
| `nvidia-smi` ou `javac`: `command not found` | falta instalar o programa (seção 4.1), ou o Git Bash foi aberto antes da instalação | instale e abra o Git Bash de novo |
| `~/.cargo/bin/cargo`: `No such file or directory` | o Rust não foi instalado | rode o `rustup-init.exe` como na seção 4.1 |
| uma verificação do labval-gpu responde `FAIL (max=a-step-exited-with-` e um número | um dos programas da verificação parou com erro (por exemplo, não encontrou a placa, ou o Windows o encerrou por falta de memória) | rode o `nvidia-smi` para ver se a placa responde; feche outros programas e rode a verificação de novo (com menos de 32 GB de memória, os maiores tamanhos podem nunca caber) |
| uma linha do labval-gpu diz `NOT-RUN (printed nothing` | a verificação não imprimiu resultado nenhum, por exemplo porque o programa que gera a economia dela parou com erro | rode o comando que a linha traz, que mostra o erro |

## 6. Linux e macOS

O closure-br e o equilibrium-cost usam só Python e devem rodar do mesmo jeito em Linux ou macOS,
num terminal comum (às vezes com `python3` no lugar de `python`), mas isso não foi testado. O
labval-gpu só roda no Windows.
