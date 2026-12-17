#!/usr/bin/env python3
"""
Modelo 3D paramétrico em FreeCAD: Suporte de Parede para Guitarra (Estilo Morcego)
Baseado no desenho técnico:
  - Envergadura total (Asa esquerda + Base central + Asa direita): 260 mm
  - Altura total: 105 mm
  - Profundidade total (parede até a ponta do gancho): 80 mm
  - Placa de fixação central: 25 mm de largura x 15 mm de espessura x 105 mm de altura
  - Furos de fixação: 3 furos Ø 6,5 mm (com escareado frontal) espaçados em 35 mm
  - Espessura da asa: 4 mm (com nervuras estruturais em relevo)
  - Gancho: haste dupla em U com revestimento em espuma Ø 30 mm e batentes frontais
  - Encaixes mecânicos com folga de 0,25 mm para impressão 3D e exportação automática em STL

Como executar:
  1) Pelo terminal com Python:  python3 suporte_guitarra_morcego.py
     (abre automaticamente o FreeCAD com o modelo 3D e gera os .STL na pasta stl/)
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
# PARÂMETROS DIMENSIONAIS (em mm, conforme desenho técnico)
# ==============================================================================
WINGSPAN_TOTAL = 260.0       # Envergadura total (Vista Frontal)
TOTAL_HEIGHT = 105.0         # Altura total (Vista Frontal / Lateral)
TOTAL_DEPTH = 80.0           # Profundidade máxima da parede até a ponta (Vista Lateral)

BASE_WIDTH = 25.0            # Largura da placa de fixação (Detalhes do Suporte)
BASE_THICKNESS = 15.0        # Espessura da base central (Vista Lateral / Superior)
HOLE_DIAMETER = 6.5          # Ø 6,5 mm furos de fixação (Corte A-A)
HOLE_COUNTERSINK_D = 11.0    # Escareado frontal para parafusos M4/M5
HOLE_COUNTERSINK_DEPTH = 2.5
HOLE_Z_POSITIONS = [25.0, 60.0, 95.0]  # Espaçamento de 35 mm entre furos

WING_THICKNESS = 4.0         # Espessura da asa: 4 mm (Detalhes do Suporte)
WING_Y_START = 4.0           # Posição Y da face traseira da asa
WING_RIB_WIDTH = 3.2         # Largura das nervuras em relevo

HOOK_CORE_DIAMETER = 16.0    # Diâmetro da haste estrutural interna do gancho
HOOK_FOAM_DIAMETER = 30.0    # Ø 30 mm (com espuma) (Vista Lateral / Corte A-A)
HOOK_ATTACH_Z = 11.5         # Altura do encaixe do gancho (abaixo do furo inferior)

# Parâmetros de encaixe para impressão 3D
PRINT_CLEARANCE = 0.25       # Folga por lado (0,25 mm) para montagem sem lixamento excessivo
WING_TENON_Z = [46.0, 72.0]  # Alturas dos 2 pinos/espigas de encaixe de cada asa
WING_TENON_DEPTH = 5.5       # Profundidade da espiga da asa dentro da base
WING_TENON_H = 9.5           # Altura (Z) da espiga da asa
WING_TENON_T = 2.5           # Espessura (Y) da espiga da asa

HOOK_SOCKET_SIZE = 13.5      # Cavidade quadrada na base (anti-giro)
HOOK_SOCKET_DEPTH = 10.0     # Profundidade do encaixe do gancho na base


def make_bspline_wire(points, closed=False):
    """Cria um Wire suave a partir de uma lista de pontos 3D usando B-Spline."""
    vecs = [FreeCAD.Vector(p[0], p[1], p[2]) for p in points]
    spline = Part.BSplineCurve()
    spline.interpolate(vecs, PeriodicFlag=closed)
    return Part.Wire([spline.toShape()])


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


def build_central_base():
    """Constrói a Base Central com furos de fixação e cavidades de encaixe."""
    r = BASE_WIDTH / 2.0  # 12.5 mm
    z_bot_center = r
    z_top_center = TOTAL_HEIGHT - r  # 92.5 mm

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

    # 3 furos de fixação Ø 6,5 mm com escareado frontal (espaçados em 35 mm)
    hole_r = HOLE_DIAMETER / 2.0
    cs_r = HOLE_COUNTERSINK_D / 2.0
    for z_h in HOLE_Z_POSITIONS:
        cyl = Part.makeCylinder(
            hole_r,
            BASE_THICKNESS + 2.0,
            FreeCAD.Vector(0, -1.0, z_h),
            FreeCAD.Vector(0, 1, 0),
        )
        base_solid = base_solid.cut(cyl)

        cone = Part.makeCone(
            hole_r,
            cs_r,
            HOLE_COUNTERSINK_DEPTH + 0.5,
            FreeCAD.Vector(0, BASE_THICKNESS - HOLE_COUNTERSINK_DEPTH, z_h),
            FreeCAD.Vector(0, 1, 0),
        )
        base_solid = base_solid.cut(cone)

    # Cavidades laterais para encaixe das asas (com folga PRINT_CLEARANCE)
    pocket_depth = WING_TENON_DEPTH + 0.5
    pocket_h = WING_TENON_H + 2 * PRINT_CLEARANCE
    pocket_t = WING_TENON_T + 2 * PRINT_CLEARANCE
    wing_y_center = WING_Y_START + WING_THICKNESS / 2.0

    for side in (-1, 1):
        for z_t in WING_TENON_Z:
            cx = side * (r - pocket_depth / 2.0 + 0.2)
            pocket = _make_centered_y_box(
                cx, wing_y_center, z_t,
                pocket_depth + 0.4, pocket_t, pocket_h,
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

    return base_solid


def build_right_wing():
    """
    Constrói a asa direita do morcego (X de 12.5 a 130.0 mm) com espigas de encaixe.
    """
    half_base = BASE_WIDTH / 2.0  # 12.5 mm
    half_span = WINGSPAN_TOTAL / 2.0  # 130.0 mm

    top_pts = [
        (half_base - 1.0, WING_Y_START, 84.0),
        (34.0, WING_Y_START, 96.0),
        (66.0, WING_Y_START, TOTAL_HEIGHT),
        (102.0, WING_Y_START, 91.0),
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
        (26.0, WING_Y_START, 51.5),
        (half_base - 1.0, WING_Y_START, 36.0),
    ]

    edges = []
    s_top = Part.BSplineCurve()
    s_top.interpolate([FreeCAD.Vector(*p) for p in top_pts])
    edges.append(s_top.toShape())

    for seg in (scallop_1, scallop_2, scallop_3, scallop_4):
        s_seg = Part.BSplineCurve()
        s_seg.interpolate([FreeCAD.Vector(*p) for p in seg])
        edges.append(s_seg.toShape())

    p_root_bot = FreeCAD.Vector(half_base - 1.0, WING_Y_START, 36.0)
    p_root_top = FreeCAD.Vector(half_base - 1.0, WING_Y_START, 84.0)
    edges.append(Part.LineSegment(p_root_bot, p_root_top).toShape())

    wire = Part.Wire(Part.sortEdges(edges)[0])
    face = Part.Face(wire)
    wing_plate = face.extrude(FreeCAD.Vector(0, WING_THICKNESS, 0))

    # Nervuras estruturais em relevo na face frontal da asa
    y_front = WING_Y_START + WING_THICKNESS
    y_rib = y_front - 0.3
    rib_r = WING_RIB_WIDTH / 2.0 + 0.2

    shoulder = (62.0, y_rib, 97.0)
    rib_paths = [
        [shoulder, (50.0, y_rib, 72.0), (40.5, y_rib, 50.0)],
        [shoulder, (68.0, y_rib, 70.0), (72.0, y_rib, 46.5)],
        [shoulder, (86.0, y_rib, 72.0), (102.5, y_rib, 50.0)],
        [(half_base, y_rib, 84.0), (34.0, y_rib, 95.0), (66.0, y_rib, 102.8), (101.0, y_rib, 89.5), (127.0, y_rib, 59.0)],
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

    # Recorta a parte interna que entra na Base Central (X < 12.5 mm)
    clip_box = Part.makeBox(20.0, 40.0, 140.0, FreeCAD.Vector(half_base - 20.0, -10.0, -10.0))
    wing_solid = wing_solid.cut(clip_box)

    # Adiciona 2 espigas de encaixe que entram nas cavidades da Base Central
    wing_y_center = WING_Y_START + WING_THICKNESS / 2.0
    tenons = []
    for z_t in WING_TENON_Z:
        tenon = _make_centered_y_box(
            half_base - WING_TENON_DEPTH / 2.0 + 0.25,
            wing_y_center,
            z_t,
            WING_TENON_DEPTH + 0.5,
            WING_TENON_T,
            WING_TENON_H,
        )
        tenons.append(tenon)

    return wing_solid.fuse(tenons)


def _right_hook_arm_points():
    """Retorna os pontos 3D da linha de centro do braço direito do gancho (profundidade total ~80 mm)."""
    return [
        (0.0, BASE_THICKNESS + 5.0, HOOK_ATTACH_Z),
        (14.0, 28.0, HOOK_ATTACH_Z - 0.5),
        (27.0, 42.5, HOOK_ATTACH_Z + 2.5),
        (33.5, 58.0, HOOK_ATTACH_Z + 12.0),
        (34.5, 68.0, HOOK_ATTACH_Z + 25.0),
    ]


def build_hook_core():
    """Constrói a haste estrutural do gancho (Ø 16 mm) com espiga quadrada anti-giro."""
    r_core = HOOK_CORE_DIAMETER / 2.0

    # Espiga quadrada que entra na cavidade da Base Central (com folga PRINT_CLEARANCE)
    tenon_size = HOOK_SOCKET_SIZE - 2 * PRINT_CLEARANCE
    tenon_len = HOOK_SOCKET_DEPTH - 0.5
    tenon = _make_centered_y_box(
        0.0,
        BASE_THICKNESS - tenon_len / 2.0 + 0.5,
        HOOK_ATTACH_Z,
        tenon_size,
        tenon_len + 1.0,
        tenon_size,
        fillet_r=1.8,
    )

    # Flange/colar central encostando na face frontal da base
    collar = Part.makeCylinder(
        11.0,
        5.0,
        FreeCAD.Vector(0, BASE_THICKNESS, HOOK_ATTACH_Z),
        FreeCAD.Vector(0, 1, 0),
    )
    stem = Part.makeCylinder(
        r_core,
        8.0,
        FreeCAD.Vector(0, BASE_THICKNESS, HOOK_ATTACH_Z),
        FreeCAD.Vector(0, 1, 0),
    )

    pts = _right_hook_arm_points()
    spine = make_bspline_wire(pts, closed=False)
    v0 = FreeCAD.Vector(*pts[0])
    v1 = FreeCAD.Vector(*pts[1])
    tangent = (v1 - v0).normalize()
    prof = Part.Wire([Part.makeCircle(r_core, v0, tangent)])
    arm_right = spine.makePipeShell([prof], True, False)
    arm_right = arm_right.fuse(Part.makeSphere(r_core, FreeCAD.Vector(*pts[-1])))

    arm_left = arm_right.mirror(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0))

    return tenon.fuse([collar, stem, arm_right, arm_left])


def build_right_foam_sleeve():
    """Constrói o revestimento em espuma de alta densidade (Ø 30 mm) e o batente frontal."""
    r_foam = HOOK_FOAM_DIAMETER / 2.0  # 15.0 mm
    r_core = HOOK_CORE_DIAMETER / 2.0  # 8.0 mm

    pts = _right_hook_arm_points()
    foam_pts = [
        (16.0, 30.0, HOOK_ATTACH_Z),
        (27.0, 42.5, HOOK_ATTACH_Z + 2.5),
        (33.2, 57.0, HOOK_ATTACH_Z + 11.0),
        (34.2, 64.5, HOOK_ATTACH_Z + 19.5),
    ]
    spine = make_bspline_wire(foam_pts, closed=False)
    v0 = FreeCAD.Vector(*foam_pts[0])
    v1 = FreeCAD.Vector(*foam_pts[1])
    tangent = (v1 - v0).normalize()

    outer_prof = Part.Wire([Part.makeCircle(r_foam, v0, tangent)])
    foam_outer = spine.makePipeShell([outer_prof], True, False)

    v_cap_start = FreeCAD.Vector(*foam_pts[-1])
    v_tip = FreeCAD.Vector(*pts[-1])
    tip_dir = (v_tip - v_cap_start).normalize()
    cap = Part.makeCylinder(r_foam - 0.5, 5.5, v_cap_start + tip_dir * 0.5, tip_dir)
    cap_top_center = v_cap_start + tip_dir * 6.0
    cap_chamfer = Part.makeCone(r_foam - 0.5, r_foam - 3.0, 2.5, cap_top_center, tip_dir)

    foam_total = foam_outer.fuse([cap, cap_chamfer])

    core_spine = make_bspline_wire(pts, closed=False)
    vc0 = FreeCAD.Vector(*pts[0])
    vc1 = FreeCAD.Vector(*pts[1])
    core_prof = Part.Wire([Part.makeCircle(r_core, vc0, (vc1 - vc0).normalize())])
    core_tube = core_spine.makePipeShell([core_prof], True, False)

    return foam_total.cut(core_tube)


def export_stl_files(objs_by_name, out_dir):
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

    # Exporta também o corpo completo (Base + Asas fundidos) para mesas >= 260 mm
    combined_bat = objs_by_name["Base_Central"].Shape.fuse([
        objs_by_name["Asa_Esquerda"].Shape,
        objs_by_name["Asa_Direita"].Shape,
    ])
    exported.append(_write_stl(combined_bat, "Morcego_Base_Com_Asas.stl"))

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
    asa_direita = build_right_wing()
    asa_esquerda = asa_direita.mirror(*mirror_yz)
    espuma_direita = build_right_foam_sleeve()
    espuma_esquerda = espuma_direita.mirror(*mirror_yz)

    shapes_spec = [
        ("Base_Central", build_central_base(), (0.16, 0.16, 0.18)),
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

    stl_dir, stl_files = export_stl_files(objs_by_name, out_dir)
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
