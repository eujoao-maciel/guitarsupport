# Suporte de Parede para Guitarra — Estilo Morcego

Modelo 3D paramétrico feito em Python para **FreeCAD**, com encaixes mecânicos (folga de `0,25 mm`), trava anti-arrancamento **M4** e arquivos `.STL` **validados e prontos para impressão 3D**.

![Desenho Técnico do Suporte de Guitarra Morcego](docs/desenho_tecnico.jpg)

## Sobre a peça (versão revisada para impressão e uso)

Suporte de parede para guitarra elétrica, violão aço, violão clássico ou baixo (carga recomendada de até **8 kg** dependendo do material, preenchimento, travamento M4 e fixação na parede):

- **Envergadura total:** `260 mm` (`105 mm` de altura × `~89 mm` de profundidade com batente TPU)
- **Base central reforçada:** `28 mm × 18 mm × 105 mm`, com **3 furos Ø 6,5 mm** (escareado exato **Ø 11,0 mm**) em `Z = 35,0 / 64,5 / 94,0 mm` (espaçamento de `29,5 mm`), todos livres da cavidade e do colar do gancho
- **Trava mecânica anti-arrancamento:** cavidade quadrada funda (`14 × 14 × 13 mm`) + furo transversal **Ø 4,4 mm** com rebaixos laterais para **parafuso M4×30 mm com porca** (ou pino metálico Ø 4 mm)
- **Asas (esquerda e direita):** espessura de `4,5 mm` com nervuras frontais em relevo, **face traseira rente à parede (`Y = 0`)** e **2 espigas de encaixe** também rentes à mesa de impressão (zero suporte)
- **Gancho em U:** vão útil de **`50,8–54,1 mm`** entre as espumas (acomoda guitarra elétrica, violão aço, clássico e baixo), revestimento coaxial em TPU/espuma de **Ø 30 mm** (`0,35 mm` de folga radial) e batente frontal elevado com lábio protetor

---

## Passo a passo para imprimir

### 1. Escolha os arquivos na pasta `stl/`
- **Para mesas menores (`< 260 mm`):** imprima separado:
  - `stl/Base_Central.stl`
  - `stl/Asa_Esquerda.stl` e `stl/Asa_Direita.stl`
  - `stl/Suporte_Gancho.stl`
- **Para mesas grandes (`≥ 260 mm`, ou na diagonal de `256×256 mm`):** você pode imprimir o corpo em peça única usando `stl/Morcego_Base_Com_Asas.stl` (zero cavidades internas e asas apoiadas 100% na mesa) + `stl/Suporte_Gancho.stl`.
- **Espumas (`stl/Espuma_TPU_Esquerda.stl` e `stl/Espuma_TPU_Direita.stl`):** imprima **apenas em TPU flexível** (10%–15% de preenchimento Gyroid). O furo interno é passante com `0,35 mm` de folga radial para vestir facilmente pela curva do gancho. Se não tiver TPU, use tubo de espuma EVA real (`Ø 30 mm` externo / `Ø 16 mm` interno).

### 2. Configurações recomendadas no fatiador
- **Material:** **PETG**, **ABS/ASA** ou **PLA+** (evite PLA comum sob calor ou carga contínua).
- **Orientação na mesa:**
  - `Base_Central`, `Asa_Esquerda`, `Asa_Direita` e `Morcego_Base_Com_Asas`: apoie a **face traseira plana (`Y = 0`, lado da parede)** na mesa — **sem suportes**.
  - `Suporte_Gancho`: imprima **em pé na posição de uso (`+Z` para cima)** com **suportes tipo árvore (Tree)** apenas sob a face inferior curva dos braços. Assim, as camadas contínuas em XY acompanham o esforço longitudinal de flexão (máxima resistência no encaixe da espiga).
  - `Espuma_TPU_Esquerda` e `Espuma_TPU_Direita`: imprima com a extremidade traseira plana (ou batente frontal) voltada para a mesa e suportes leves em árvore se necessário.
- **Paredes (perímetros) e preenchimento:**
  - `Base_Central` e `Suporte_Gancho`: **5 a 6 paredes** e **50%–60% de preenchimento (Gyroid)** — para a espiga e a haste do gancho, pode usar **100% local (modifier)** ou 6+ paredes.
  - `Asa_Esquerda` e `Asa_Direita`: **3 paredes** e **20% de preenchimento**.

### 3. Montagem e instalação
1. Encaixe as asas nas cavidades laterais da `Base_Central` (se usar a versão separada) e trave com cianoacrilato ou epóxi.
2. Encaixe o `Suporte_Gancho` na cavidade quadrada frontal da base (pode reforçar com epóxi) e **instale o parafuso M4×30 mm com porca (ou pino metálico Ø 4 mm)** no furo transversal lateral — isso impede o arrancamento por alavanca.
3. Vista as capas de TPU (ou espuma EVA) nos braços do gancho.
4. Fixe na parede usando **3 parafusos M4 ou M5** com buchas adequadas para o tipo de parede (ex.: bucha basculante ou química para tijolo furado). Todos os 3 furos têm acesso frontal livre mesmo com o gancho montado.

> **Dica de segurança:** para instrumentos muito pesados ou uso contínuo de longa duração, considere haste metálica ou teste o suporte com carga equivalente por 24 h antes de pendurar o instrumento.

---

## Como editar ou regenerar o modelo no FreeCAD

Se quiser ajustar dimensões ou folgas (`PRINT_CLEARANCE`), edite [suporte_guitarra_morcego.py](suporte_guitarra_morcego.py) e execute:

```bash
python3 suporte_guitarra_morcego.py
```

Ou em modo console (Windows PowerShell):

```powershell
& "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" suporte_guitarra_morcego.py
```

O script atualiza `suporte_guitarra_morcego.FCStd` e todos os 7 arquivos em `stl/`.
