#!/usr/bin/env python3
"""
Modelo 3D paramétrico em FreeCAD: Suporte de Parede para Guitarra (Estilo Morcego)
Versão revisada e validada para impressão 3D e uso real:
  - Envergadura total (Asa esquerda + Base central + Asa direita): 260 mm
  - Altura total: 105 mm
  - Profundidade total (parede até a ponta do gancho): ~83 mm
  - Placa de fixação central reforçada: 28 mm x 18 mm x 105 mm
  - 3 furos de fixação Ø 6,5 mm com escareado real Ø 11,0 mm (espaçados em 29,5 mm,
    totalmente livres da cavidade e do colar do gancho)
  - Trava mecânica anti-arrancamento: furo transversal Ø 4,4 mm (parafuso M4x30 + porca
    ou pino metálico) atravessando a Base Central e a espiga do gancho
  - Asas com face traseira rente à parede (Y = 0) e espigas rentes à mesa de impressão:
    zero suportes em peça única (Morcego_Base_Com_Asas.stl) e zero cavidades internas
  - Gancho em U com vão útil >= 52 mm entre as espumas (acomoda guitarra elétrica,
    violão aço, clássico e baixo) e batentes frontais inclinados para cima
  - Espuma TPU coaxial à curva do gancho, com folga radial de 0,35 mm, sem fendas,
    com tampão frontal fechado de proteção e acima de Z = 0
  - Encaixes mecânicos com folga de 0,25 mm por lado e exportação automática em STL

Como executar:
  1) Pelo terminal com Python:  python3 suporte_guitarra_morcego.py
  2) Diretamente pelo FreeCAD:  freecad suporte_guitarra_morcego.py
  3) Em modo console (gera .FCStd e .STL):  freecadcmd suporte_guitarra_morcego.py
"""

import os
import subprocess
import sys

try:
    import FreeCAD
    import Mesh
    import MeshPart
    import Part
except ImportError:
    script_path = os.path.abspath(__file__)
    print("Abrindo o modelo 3D no FreeCAD...")
    try:
        subprocess.Popen(["freecad", script_path])
        sys.exit(0)
    except FileNotFoundError:
        print(
            "Erro: executável 'freecad' não encontrado no PATH.\n"
            "Execute diretamente pelo FreeCAD (Macro -> Executar) ou instale o FreeCAD.",
            file=sys.stderr,
        )
        sys.exit(1)


# ==============================================================================
# PARÂMETROS DIMENSIONAIS (em mm)
# ==============================================================================
WINGSPAN_TOTAL = 260.0        # Envergadura total (Vista Frontal)
TOTAL_HEIGHT = 105.0          # Altura total (Vista Frontal / Lateral)

BASE_WIDTH = 28.0             # Largura reforçada da placa central (paredes laterais 7 mm)
BASE_THICKNESS = 18.0         # Espessura reforçada da base (cavidade mais funda = menos alavanca)
HOLE_DIAMETER = 6.5           # Ø 6,5 mm furos de fixação na parede
HOLE_COUNTERSINK_D = 11.0     # Ø 11,0 mm escareado real na face frontal (Y = BASE_THICKNESS)
HOLE_COUNTERSINK_DEPTH = 2.5
# Parafuso inferior afastado do gancho: parede de 8,5 mm acima da cavidade e 5,0 mm livre do colar
HOLE_Z_POSITIONS = [35.0, 64.5, 94.0]  # Espaçamento uniforme de 29,5 mm

WING_THICKNESS = 4.5          # Espessura da asa (mais rígida)
WING_Y_START = 0.0            # Rente à parede e à mesa de impressão (zero suporte na peça única!)
WING_RIB_WIDTH = 3.2          # Largura das nervuras em relevo

HOOK_CORE_DIAMETER = 16.0     # Ø 16 mm haste estrutural interna do gancho
HOOK_FOAM_DIAMETER = 30.0     # Ø 30 mm revestimento externo em espuma/TPU
HOOK_FOAM_CLEARANCE = 0.35    # Folga radial para vestir o TPU sobre a haste curva
HOOK_ATTACH_Z = 14.0          # Centrado no arco inferior (BASE_WIDTH / 2)

# Parâmetros de encaixe para impressão 3D
PRINT_CLEARANCE = 0.25        # Folga por lado (0,25 mm)
WING_TENON_Z = [48.5, 78.5]   # Alturas das 2 espigas (livres dos 3 escareados)
WING_TENON_DEPTH = 6.0        # Profundidade da espiga dentro da base
WING_TENON_H = 9.0            # Altura (Z) da espiga
WING_TENON_T = 3.0            # Espessura (Y) da espiga, rente a Y = 0 (zero overhang!)

HOOK_SOCKET_SIZE = 14.0       # Cavidade quadrada na base (anti-giro)
HOOK_SOCKET_DEPTH = 13.0      # Cavidade funda (13 mm) reduz força de alavanca
HOOK_COLLAR_RADIUS = 10.5     # Top Z = 24,5 mm (5,0 mm livre do escareado inferior em Z = 29,5)

# Trava mecânica transversal M4 (evita arrancamento do gancho por alavanca)
LOCK_PIN_Y = 11.5             # Centro da espiga (Y = 5,5..18,0 -> margens de 3,8 e 4,3 mm)
LOCK_PIN_Z = HOOK_ATTACH_Z
LOCK_PIN_DIAMETER = 4.4       # Passante para parafuso M4x30 ou pino Ø 4 mm
LOCK_PIN_CBORE_D = 8.2        # Rebaixo lateral raso para cabeça/porca M4
LOCK_PIN_CBORE_DEPTH = 3.2


def make_bspline_curve(points, closed=False):
    """Cria uma curva B-Spline interpolada pelos pontos 3D."""
    vecs = [FreeCAD.Vector(p[0], p[1], p[2]) for p in points]
    spline = Part.BSplineCurve()
    spline.interpolate(vecs, PeriodicFlag=closed)
    return spline


def make_bspline_wire(points, closed=False):
    """Cria um Wire suave a partir de uma lista de pontos 3D usando B-Spline."""
    return Part.Wire([make_bspline_curve(points, closed=closed).toShape()])


def _make_centered_y_box(cx, cy, cz, sx, sy, sz, fillet_r=0.0):
    """Cria uma caixa centrada em (cx, cy, cz) opcionalmente com cantos arredondados no plano XZ."""
    box = Part.makeBox(
        sx,
        sy,
        sz,
        FreeCAD.Vector(cx - sx / 2.0, cy - sy / 2.0, cz - sz / 2.0),
    )
    if fillet_r > 0.0:
        y_edges = [
            e for e in box.Edges
            if abs(e.Vertexes[0].Point.x - e.Vertexes[1].Point.x) < 1e-4
            and abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) < 1e-4
        ]
        if y_edges:
            box = box.makeFillet(fillet_r, y_edges)
    return box


def _make_countersink_cone(z_h):
    """Cria cone de escareado com diâmetro exato HOLE_COUNTERSINK_D na face Y = BASE_THICKNESS."""
    hole_r = HOLE_DIAMETER / 2.0
    cs_r = HOLE_COUNTERSINK_D / 2.0
    overshoot = 0.2
    slope = (cs_r - hole_r) / HOLE_COUNTERSINK_DEPTH
    r_front_over = cs_r + slope * overshoot
    return Part.makeCone(
        hole_r,
        r_front_over,
        HOLE_COUNTERSINK_DEPTH + overshoot,
        FreeCAD.Vector(0, BASE_THICKNESS - HOLE_COUNTERSINK_DEPTH, z_h),
        FreeCAD.Vector(0, 1, 0),
    )


def build_central_base(include_wing_pockets=True):
    """Constrói a Base Central com furos de fixação, cavidade do gancho e trava M4."""
    r = BASE_WIDTH / 2.0  # 14.0 mm
    z_bot_center = r
    z_top_center = TOTAL_HEIGHT - r  # 91.0 mm

    arc_top = Part.Arc(
        FreeCAD.Vector(-r, 0, z_top_center),
        FreeCAD.Vector(0, 0, TOTAL_HEIGHT),
        FreeCAD.Vector(r, 0, z_top_center),
    )
    line_right = Part.LineSegment(
        FreeCAD.Vector(r, 0, z_top_center),
        FreeCAD.Vector(r, 0, z_bot_center),
    )
    arc_bot = Part.Arc(
        FreeCAD.Vector(r, 0, z_bot_center),
        FreeCAD.Vector(0, 0, 0),
        FreeCAD.Vector(-r, 0, z_bot_center),
    )
    line_left = Part.LineSegment(
        FreeCAD.Vector(-r, 0, z_bot_center),
        FreeCAD.Vector(-r, 0, z_top_center),
    )

    wire = Part.Wire([
        arc_top.toShape(),
        line_right.toShape(),
        arc_bot.toShape(),
        line_left.toShape(),
    ])
    face = Part.Face(wire)
    base_solid = face.extrude(FreeCAD.Vector(0, BASE_THICKNESS, 0))

    # Chanfro suave na borda frontal
    front_edges = [
        e for e in base_solid.Edges
        if all(abs(v.Point.y - BASE_THICKNESS) < 1e-4 for v in e.Vertexes)
    ]
    if front_edges:
        base_solid = base_solid.makeFillet(2.0, front_edges)

    # 3 furos de fixação Ø 6,5 mm com escareado exato Ø 11,0 mm na face frontal
    hole_r = HOLE_DIAMETER / 2.0
    for z_h in HOLE_Z_POSITIONS:
        cyl = Part.makeCylinder(
            hole_r,
            BASE_THICKNESS + 2.0,
            FreeCAD.Vector(0, -1.0, z_h),
            FreeCAD.Vector(0, 1, 0),
        )
        base_solid = base_solid.cut(cyl)
        base_solid = base_solid.cut(_make_countersink_cone(z_h))

    # Cavidades laterais para encaixe das asas (somente na versão separada!)
    # Abertas na face traseira (Y = 0) para que as espigas assentem rentes à mesa.
    if include_wing_pockets:
        pocket_depth = WING_TENON_DEPTH + 0.5
        pocket_h = WING_TENON_H + 2 * PRINT_CLEARANCE
        pocket_t = WING_TENON_T + PRINT_CLEARANCE  # Y de -0.5 até WING_TENON_T + 0.25

        for side in (-1, 1):
            for z_t in WING_TENON_Z:
                x0 = side * r - (pocket_depth if side == 1 else -0.5)
                pocket = Part.makeBox(
                    pocket_depth + 0.5,
                    pocket_t + 0.5,
                    pocket_h,
                    FreeCAD.Vector(x0, -0.5, z_t - pocket_h / 2.0),
                )
                base_solid = base_solid.cut(pocket)

    # Cavidade quadrada anti-giro para encaixe do gancho na parte frontal inferior
    socket = _make_centered_y_box(
        0.0,
        BASE_THICKNESS - HOOK_SOCKET_DEPTH / 2.0 + 0.5,
        HOOK_ATTACH_Z,
        HOOK_SOCKET_SIZE,
        HOOK_SOCKET_DEPTH + 1.0,
        HOOK_SOCKET_SIZE,
        fillet_r=2.0,
    )
    base_solid = base_solid.cut(socket)

    # Furo transversal para trava mecânica M4 + rebaixos laterais rasos
    pin_cyl = Part.makeCylinder(
        LOCK_PIN_DIAMETER / 2.0,
        BASE_WIDTH + 4.0,
        FreeCAD.Vector(-r - 2.0, LOCK_PIN_Y, LOCK_PIN_Z),
        FreeCAD.Vector(1, 0, 0),
    )
    base_solid = base_solid.cut(pin_cyl)

    for side in (-1, 1):
        cb_x = side * (r - LOCK_PIN_CBORE_DEPTH) if side == 1 else -r - 0.5
        cb_len = LOCK_PIN_CBORE_DEPTH + 0.5
        cbore = Part.makeCylinder(
            LOCK_PIN_CBORE_D / 2.0,
            cb_len,
            FreeCAD.Vector(cb_x, LOCK_PIN_Y, LOCK_PIN_Z),
            FreeCAD.Vector(1, 0, 0),
        )
        base_solid = base_solid.cut(cbore)

    return base_solid


def build_right_wing(include_tenons=True, overlap_into_base=0.0):
    """
    Constrói a asa direita do morcego (X de 14.0 a 130.0 mm), rente a Y = 0.
    Quando include_tenons=True, adiciona 2 espigas rentes à face traseira (Y = 0).
    Quando include_tenons=False e overlap_into_base > 0, estende a raiz dentro da
    base para fusão sólida sem cavidades em Morcego_Base_Com_Asas.stl.
    """
    half_base = BASE_WIDTH / 2.0  # 14.0 mm
    half_span = WINGSPAN_TOTAL / 2.0  # 130.0 mm

    top_pts = [
        (half_base - 2.0, WING_Y_START, 86.0),
        (36.0, WING_Y_START, 96.5),
        (68.0, WING_Y_START, TOTAL_HEIGHT),
        (103.0, WING_Y_START, 91.0),
        (half_span, WING_Y_START, 58.0),
    ]

    scallop_1 = [
        (half_span, WING_Y_START, 58.0),
        (117.0, WING_Y_START, 61.5),
        (103.0, WING_Y_START, 48.0),
    ]
    scallop_2 = [
        (103.0, WING_Y_START, 48.0),
        (88.0, WING_Y_START, 57.5),
        (72.0, WING_Y_START, 44.0),
    ]
    scallop_3 = [
        (72.0, WING_Y_START, 44.0),
        (56.0, WING_Y_START, 55.5),
        (40.0, WING_Y_START, 48.0),
    ]
    scallop_4 = [
        (40.0, WING_Y_START, 48.0),
        (26.5, WING_Y_START, 51.0),
        (half_base - 2.0, WING_Y_START, 38.0),
    ]

    edges = []
    s_top = Part.BSplineCurve()
    s_top.interpolate([FreeCAD.Vector(*p) for p in top_pts])
    edges.append(s_top.toShape())

    for seg in (scallop_1, scallop_2, scallop_3, scallop_4):
        s_seg = Part.BSplineCurve()
        s_seg.interpolate([FreeCAD.Vector(*p) for p in seg])
        edges.append(s_seg.toShape())

    p_root_bot = FreeCAD.Vector(half_base - 2.0, WING_Y_START, 38.0)
    p_root_top = FreeCAD.Vector(half_base - 2.0, WING_Y_START, 86.0)
    edges.append(Part.LineSegment(p_root_bot, p_root_top).toShape())

    wire = Part.Wire(Part.sortEdges(edges)[0])
    face = Part.Face(wire)
    wing_plate = face.extrude(FreeCAD.Vector(0, WING_THICKNESS, 0))

    # Nervuras estruturais em relevo na face frontal da asa
    y_front = WING_Y_START + WING_THICKNESS
    y_rib = y_front - 0.3
    rib_r = WING_RIB_WIDTH / 2.0 + 0.2

    shoulder = (64.0, y_rib, 97.0)
    rib_paths = [
        [shoulder, (51.0, y_rib, 72.0), (40.5, y_rib, 50.0)],
        [shoulder, (69.0, y_rib, 70.0), (72.0, y_rib, 46.5)],
        [shoulder, (87.0, y_rib, 72.0), (102.5, y_rib, 50.0)],
        [
            (half_base - 1.0, y_rib, 86.0),
            (36.0, y_rib, 95.5),
            (68.0, y_rib, 102.8),
            (101.5, y_rib, 89.5),
            (127.0, y_rib, 59.0),
        ],
    ]

    ribs = []
    for path in rib_paths:
        spine = make_bspline_wire(path, closed=False)
        v0 = FreeCAD.Vector(*path[0])
        v1 = FreeCAD.Vector(*path[1])
        tangent = (v1 - v0).normalize()
        prof_wire = Part.Wire([Part.makeCircle(rib_r, v0, tangent)])
        try:
            ribs.append(spine.makePipeShell([prof_wire], True, False))
        except Exception:
            pass

    wing_solid = wing_plate.fuse(ribs) if ribs else wing_plate

    # Recorta a parte interna que entra na Base Central
    clip_x = half_base - overlap_into_base
    clip_box = Part.makeBox(25.0, 40.0, 140.0, FreeCAD.Vector(clip_x - 25.0, -10.0, -10.0))
    wing_solid = wing_solid.cut(clip_box)

    if include_tenons:
        # 2 espigas rentes a Y = 0 (zero overhang ao imprimir a asa deitada!)
        tenons = []
        for z_t in WING_TENON_Z:
            tenon = Part.makeBox(
                WING_TENON_DEPTH + 0.5,
                WING_TENON_T,
                WING_TENON_H,
                FreeCAD.Vector(
                    half_base - WING_TENON_DEPTH,
                    WING_Y_START,
                    z_t - WING_TENON_H / 2.0,
                ),
            )
            tenons.append(tenon)
        wing_solid = wing_solid.fuse(tenons)

    return wing_solid


def _right_hook_arm_points():
    """
    Linha de centro do braço direito do gancho.
    Projetada para manter vão livre >= 52 mm entre as espumas (Ø 30 mm) na região
    de apoio do braço e subir suavemente nas pontas (profundidade total ~83 mm).
    """
    return [
        (0.0, BASE_THICKNESS + 9.0, HOOK_ATTACH_Z),     # (0.0, 27.0, 14.0) -> face traseira Y>=19 (zero colisão)
        (18.5, 30.0, HOOK_ATTACH_Z),                    # abertura ampla livre da base (Y=18)
        (37.5, 38.5, HOOK_ATTACH_Z + 1.5),              # transição suave
        (41.5, 50.0, HOOK_ATTACH_Z + 2.5),              # início do berço: vão espuma ~53 mm
        (42.0, 62.0, HOOK_ATTACH_Z + 7.5),              # meio do berço: vão espuma ~54 mm
        (41.5, 73.0, HOOK_ATTACH_Z + 17.5),             # ponta elevada (batente frontal)
    ]


def _make_sub_curve(curve, u_start, u_end, n_samples=20):
    """Amostra um sub-trecho exato [u_start, u_end] de uma curva B-Spline."""
    us = [u_start + (u_end - u_start) * i / (n_samples - 1) for i in range(n_samples)]
    pts = [curve.value(u) for u in us]
    sub = Part.BSplineCurve()
    sub.interpolate(pts)
    return sub


def _make_pipe_along_curve(curve, radius):
    """Varre um círculo perpendicular à tangente inicial ao longo da curva."""
    u0 = curve.FirstParameter
    p0 = curve.value(u0)
    t0 = curve.tangent(u0)[0].normalize()
    prof = Part.Wire([Part.makeCircle(radius, p0, t0)])
    wire = Part.Wire([curve.toShape()])
    return wire.makePipeShell([prof], True, False)


def build_hook_core():
    """Constrói a haste estrutural do gancho (Ø 16 mm) com espiga quadrada e furo M4."""
    r_core = HOOK_CORE_DIAMETER / 2.0

    # Espiga quadrada com folga PRINT_CLEARANCE (0,25 mm/lado) e 0,5 mm no fundo
    tenon_size = HOOK_SOCKET_SIZE - 2 * PRINT_CLEARANCE  # 13,5 mm
    tenon_len = HOOK_SOCKET_DEPTH - 0.5                  # 12,5 mm
    tenon = _make_centered_y_box(
        0.0,
        BASE_THICKNESS - tenon_len / 2.0 + 0.5,
        HOOK_ATTACH_Z,
        tenon_size,
        tenon_len + 1.0,
        tenon_size,
        fillet_r=1.8,
    )

    # Colar central compacto (top Z = 24,5 mm -> 5,0 mm livre do escareado inferior!)
    collar = Part.makeCylinder(
        HOOK_COLLAR_RADIUS,
        4.5,
        FreeCAD.Vector(0, BASE_THICKNESS, HOOK_ATTACH_Z),
        FreeCAD.Vector(0, 1, 0),
    )
    stem = Part.makeCylinder(
        r_core,
        9.0,
        FreeCAD.Vector(0, BASE_THICKNESS, HOOK_ATTACH_Z),
        FreeCAD.Vector(0, 1, 0),
    )
    # Esfera central no Y (evita coincidência tangencial de cilindros no fuse e reforça a junção)
    hub = Part.makeSphere(r_core + 0.4, FreeCAD.Vector(0.0, BASE_THICKNESS + 9.0, HOOK_ATTACH_Z))

    arm_curve = make_bspline_curve(_right_hook_arm_points(), closed=False)
    arm_right = _make_pipe_along_curve(arm_curve, r_core)
    p_tip = arm_curve.value(arm_curve.LastParameter)
    arm_right = arm_right.fuse(Part.makeSphere(r_core, p_tip))
    arm_left = arm_right.mirror(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0))

    hook_solid = tenon.fuse(collar).fuse(stem).fuse(hub).fuse(arm_right).fuse(arm_left)
    assert hook_solid.BoundBox.YMax > 65.0 and hook_solid.BoundBox.XMax > 40.0, (
        f"Falha ao fundir Suporte_Gancho: BoundBox={hook_solid.BoundBox}"
    )

    # Furo transversal M4 alinhado ao furo da Base Central
    pin_cyl = Part.makeCylinder(
        LOCK_PIN_DIAMETER / 2.0,
        HOOK_SOCKET_SIZE + 6.0,
        FreeCAD.Vector(-(HOOK_SOCKET_SIZE / 2.0 + 3.0), LOCK_PIN_Y, LOCK_PIN_Z),
        FreeCAD.Vector(1, 0, 0),
    )
    return hook_solid.cut(pin_cyl)


def _find_param_for_y(curve, target_y, n_scan=200):
    """Encontra o parâmetro u na curva onde Y == target_y."""
    u0, u1 = curve.FirstParameter, curve.LastParameter
    best_u = u0
    best_err = float("inf")
    for i in range(n_scan + 1):
        u = u0 + (u1 - u0) * i / n_scan
        err = abs(curve.value(u).y - target_y)
        if err < best_err:
            best_err = err
            best_u = u
    return best_u


def build_right_foam_sleeve():
    """
    Constrói a capa em TPU/espuma (Ø 30 mm) coaxial à curva exata do braço do gancho:
      - Zero fenda entre tubo e batente frontal (alinhados à mesma tangente)
      - Furo interno com folga radial de 0,35 mm (Ø 16,7 mm)
      - Tampão frontal fechado com almofada maciça de proteção (~3,5 mm na ponta)
      - Mantém toda a geometria acima de Z = 0
    """
    r_foam = HOOK_FOAM_DIAMETER / 2.0                   # 15.0 mm
    r_bore = HOOK_CORE_DIAMETER / 2.0 + HOOK_FOAM_CLEARANCE  # 8.35 mm

    arm_curve = make_bspline_curve(_right_hook_arm_points(), closed=False)
    u_start = _find_param_for_y(arm_curve, 39.5)
    u_end = arm_curve.LastParameter

    # Tubo externo coaxial do início do berço até o fim do braço
    foam_curve = _make_sub_curve(arm_curve, u_start, u_end, n_samples=24)
    foam_outer = _make_pipe_along_curve(foam_curve, r_foam)

    # Batente frontal coaxial (sobrepõe 2,5 mm ao longo da tangente -> zero fenda!)
    # Estende 9,0 mm além de p_tip -> recuo protetor de ~1 mm em relação à esfera Ø16
    p_tip = arm_curve.value(u_end)
    t_tip = arm_curve.tangent(u_end)[0].normalize()

    cap_back = p_tip - t_tip * 2.5
    cap_body = Part.makeCylinder(r_foam + 1.0, 8.0, cap_back, t_tip)
    cap_chamfer = Part.makeCone(
        r_foam + 1.0,
        r_foam - 2.5,
        2.5,
        cap_back + t_tip * 8.0,
        t_tip,
    )
    foam_total = foam_outer.fuse([cap_body, cap_chamfer])

    # Furo interno coaxial em uma única spline estendida reta após p_tip
    # (zero costura cilíndrica, 100% estanque, folga radial 0,35 mm).
    u_bore_start = _find_param_for_y(arm_curve, 33.5)
    us = [u_bore_start + (u_end - u_bore_start) * i / 25 for i in range(26)]
    bore_pts = [arm_curve.value(u) for u in us]
    bore_pts.append(p_tip + t_tip * 6.0)
    bore_pts.append(p_tip + t_tip * 14.0)
    bore_curve = Part.BSplineCurve()
    bore_curve.interpolate(bore_pts)
    bore_solid = _make_pipe_along_curve(bore_curve, r_bore)

    return foam_total.cut(bore_solid)


def build_combined_bat():
    """
    Constrói o corpo único Base + Asas para mesas >= 260 mm:
      - Base SEM cavidades das asas (zero ocos internos!)
      - Asas rentes a Y = 0 (zero suporte embaixo das asas!)
    """
    solid_base = build_central_base(include_wing_pockets=False)
    wing_r_solid = build_right_wing(include_tenons=False, overlap_into_base=2.0)
    wing_l_solid = wing_r_solid.mirror(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0))
    return solid_base.fuse([wing_l_solid, wing_r_solid]).removeSplitter()


def export_stl_files(objs_by_name, combined_shape, out_dir):
    """Exporta todas as peças individuais e o conjunto Base+Asas em STL de alta resolução."""
    stl_dir = os.path.join(out_dir, "stl")
    os.makedirs(stl_dir, exist_ok=True)

    def _write_stl(shape, filename):
        path = os.path.join(stl_dir, filename)
        mesh = MeshPart.meshFromShape(
            Shape=shape,
            LinearDeflection=0.05,
            AngularDeflection=0.2,
            Relative=False,
        )
        mesh.write(path)
        return path

    exported = []
    stl_map = [
        ("Base_Central", "Base_Central.stl"),
        ("Asa_Esquerda", "Asa_Esquerda.stl"),
        ("Asa_Direita", "Asa_Direita.stl"),
        ("Suporte_Gancho", "Suporte_Gancho.stl"),
        ("Espuma_Esquerda", "Espuma_TPU_Esquerda.stl"),
        ("Espuma_Direita", "Espuma_TPU_Direita.stl"),
    ]
    for obj_name, stl_name in stl_map:
        exported.append(_write_stl(objs_by_name[obj_name].Shape, stl_name))

    exported.append(_write_stl(combined_shape, "Morcego_Base_Com_Asas.stl"))
    return stl_dir, exported


def create_model():
    """Monta todos os componentes no documento ativo do FreeCAD e salva .FCStd + .STL."""
    doc_name = "Suporte_Guitarra_Morcego"
    if FreeCAD.ActiveDocument and FreeCAD.ActiveDocument.Name == doc_name:
        doc = FreeCAD.ActiveDocument
        for obj in list(doc.Objects):
            doc.removeObject(obj.Name)
    else:
        doc = FreeCAD.newDocument(doc_name)

    mirror_yz = (FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0))
    asa_direita = build_right_wing(include_tenons=True)
    asa_esquerda = asa_direita.mirror(*mirror_yz)
    espuma_direita = build_right_foam_sleeve()
    espuma_esquerda = espuma_direita.mirror(*mirror_yz)

    shapes_spec = [
        ("Base_Central", build_central_base(include_wing_pockets=True), (0.16, 0.16, 0.18)),
        ("Asa_Esquerda", asa_esquerda, (0.18, 0.18, 0.20)),
        ("Asa_Direita", asa_direita, (0.18, 0.18, 0.20)),
        ("Suporte_Gancho", build_hook_core(), (0.14, 0.14, 0.16)),
        ("Espuma_Esquerda", espuma_esquerda, (0.10, 0.10, 0.11)),
        ("Espuma_Direita", espuma_direita, (0.10, 0.10, 0.11)),
    ]

    created_objects = []
    objs_by_name = {}
    for name, shape, color in shapes_spec:
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        if FreeCAD.GuiUp and hasattr(obj, "ViewObject") and obj.ViewObject:
            obj.ViewObject.ShapeColor = color
            obj.ViewObject.DisplayMode = "Shaded"
        created_objects.append(obj)
        objs_by_name[name] = obj

    doc.recompute()

    out_dir = os.path.dirname(os.path.abspath(__file__))
    fcstd_path = os.path.join(out_dir, "suporte_guitarra_morcego.FCStd")
    doc.saveAs(fcstd_path)
    print(f"Modelo FreeCAD salvo em: {fcstd_path}")

    combined_bat = build_combined_bat()
    stl_dir, stl_files = export_stl_files(objs_by_name, combined_bat, out_dir)
    print(f"Arquivos STL exportados em: {stl_dir} ({len(stl_files)} arquivos)")

    if FreeCAD.GuiUp:
        try:
            import FreeCADGui
            view = FreeCADGui.ActiveDocument.ActiveView
            view.viewIsometric()
            view.fitAll()
        except Exception as exc:
            print(f"Aviso ao ajustar câmera: {exc}")

    return doc, created_objects


def main():
    doc, objs = create_model()
    for o in objs:
        bb = o.Shape.BoundBox
        print(
            f" - {o.Name:18s} | válido={o.Shape.isValid()} | "
            f"X:[{bb.XMin:.1f}, {bb.XMax:.1f}] "
            f"Y:[{bb.YMin:.1f}, {bb.YMax:.1f}] "
            f"Z:[{bb.ZMin:.1f}, {bb.ZMax:.1f}]"
        )


main()
