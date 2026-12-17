# Suporte de Parede para Guitarra — Estilo Morcego

Modelo 3D paramétrico feito em Python para **FreeCAD**, baseado em desenho técnico, com encaixes mecânicos (folga de `0,25 mm`) e arquivos `.STL` prontos para impressão 3D.

![Desenho Técnico do Suporte de Guitarra Morcego](docs/desenho_tecnico.jpg)

## Sobre a peça

Suporte de parede para guitarra/baixo (carga recomendada de até **8 kg** dependendo do material, preenchimento e fixação na parede):

- **Envergadura total:** `260 mm` (`105 mm` de altura × `80 mm` de profundidade)
- **Base central reforçada:** `25 mm × 15 mm × 105 mm`, com **3 furos Ø 6,5 mm** (escareados) espaçados em `35 mm` para parafusos M4/M5
- **Asas (esquerda e direita):** espessura de `4 mm` com nervuras frontais em relevo e **2 espigas de encaixe** em cada lado
- **Gancho em U:** encaixe por **espiga quadrada anti-giro** na base e revestimento com espuma de **Ø 30 mm**

---

## Passo a passo para imprimir

### 1. Escolha os arquivos na pasta `stl/`
- **Para mesas menores (`< 260 mm`):** imprima separado:
  - `stl/Base_Central.stl`
  - `stl/Asa_Esquerda.stl` e `stl/Asa_Direita.stl`
  - `stl/Suporte_Gancho.stl`
- **Para mesas grandes (`≥ 260 mm`, ou na diagonal de `256×256 mm`):** você pode imprimir o corpo em peça única usando `stl/Morcego_Base_Com_Asas.stl` + `stl/Suporte_Gancho.stl`.
- **Espumas (`stl/Espuma_TPU_Esquerda.stl` e `stl/Espuma_TPU_Direita.stl`):** imprima **apenas em TPU flexível** (10%–15% de preenchimento). Se não tiver TPU, use tubo de espuma EVA real (`Ø 30 mm` externo / `Ø 16 mm` interno).

### 2. Configurações recomendadas no fatiador
- **Material:** **PETG**, **ABS/ASA** ou **PLA+** (evite PLA comum se houver risco de calor ou carga contínua).
- **Orientação na mesa:**
  - `Base_Central`, `Asa_Esquerda` e `Asa_Direita`: apoie a **face traseira plana (lado da parede)** na mesa (sem suportes).
  - `Suporte_Gancho`: imprima **deitado lateralmente** para que as camadas acompanhem o esforço; para maior segurança em instrumentos pesados, prefira haste metálica conforme o desenho técnico.
- **Paredes (perímetros) e preenchimento:**
  - `Base_Central` e `Suporte_Gancho`: **4 a 6 paredes** e **40%–60% de preenchimento (Gyroid)**.
  - `Asa_Esquerda` e `Asa_Direita`: **3 paredes** e **20% de preenchimento**.

### 3. Montagem e instalação
1. Encaixe as asas nas cavidades laterais da `Base_Central` (use uma gota de cianoacrilato ou epóxi para travamento definitivo).
2. Encaixe o `Suporte_Gancho` na cavidade quadrada frontal da base (também pode colar com epóxi).
3. Coloque as espumas/TPU nos braços do gancho.
4. Fixe na parede usando **3 parafusos M4 ou M5** com buchas adequadas para o tipo de parede (ex.: bucha basculante ou química para tijolo furado).

---

## Como editar ou regenerar o modelo no FreeCAD

Se quiser ajustar dimensões ou folgas (`PRINT_CLEARANCE`), edite [suporte_guitarra_morcego.py](suporte_guitarra_morcego.py) e execute:

```bash
python3 suporte_guitarra_morcego.py
```

O script abre o FreeCAD com o modelo 3D carregado, salva o projeto `suporte_guitarra_morcego.FCStd` e atualiza todos os arquivos na pasta `stl/`.
