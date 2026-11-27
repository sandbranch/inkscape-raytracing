"""Regression tests for the sandbranch inkscape-1.4 branch.

They measure the traced beams: the geometry checks (reflection angle,
focal length) hold in mm, px and scaled documents, and the other tests
fail on upstream (no beams in a document without viewBox, beams shifted
by a transformed layer, clones of beams, lens focal length off).
"""

import contextlib
import io
import math
import os
import tempfile
import warnings

import inkex
import pytest

from inkscape_raytracing.lens import Lens
from inkscape_raytracing.render import Raytracing
from inkscape_raytracing.set_material import SetMaterial

NS = (
    'xmlns="http://www.w3.org/2000/svg" '
    'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
    'xmlns:xlink="http://www.w3.org/1999/xlink"'
)
# user units per mm for the three kinds of document
KINDS = {"mm": 1.0, "px": 96 / 25.4, "scaled": 0.5}
INX = os.path.join(os.path.dirname(__file__), "..", "..", "inkscape_raytracing")


def document(kind, body, width=200, height=120, layer_transform=""):
    k = KINDS[kind]
    if kind == "px":
        head = f'width="{width * k}" height="{height * k}"'
    else:
        head = (
            f'width="{width}mm" height="{height}mm" '
            f'viewBox="0 0 {width * k} {height * k}"'
        )
    tr = f' transform="{layer_transform}"' if layer_transform else ""
    return (
        f'<svg {NS} {head}><g id="layer1" inkscape:groupmode="layer"{tr}>'
        f"{body}</g></svg>"
    )


def run(effect, svg, *args):
    """Run an extension on an SVG string, return (root, stderr text)"""
    out = io.BytesIO()
    err = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "in.svg")
        with open(src, "w", encoding="utf8") as stream:
            stream.write(svg)
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            with contextlib.redirect_stderr(err):
                effect.run([*args, src], output=out)
    return inkex.load_svg(io.BytesIO(out.getvalue())).getroot(), err.getvalue()


def beams(root, k=1.0):
    """Vertices of every generated beam, in document mm"""
    result = []
    for layer in root.iter():
        if isinstance(layer, inkex.Layer) and layer.label == "generated_beams":
            for path in layer:
                pts = path.path.transform(path.composed_transform()).end_points
                result.append([(p.x / k, p.y / k) for p in pts])
    return result


def line(id_, x1, y1, x2, y2, k, desc, style="fill:none;stroke:#ff0000"):
    return (
        f'<path id="{id_}" d="M {x1 * k} {y1 * k} L {x2 * k} {y2 * k}" '
        f'style="{style}"><desc>{desc}</desc></path>'
    )


def angle(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


@pytest.mark.parametrize("kind", KINDS)
def test_mirror_reflection_angle(kind):
    """A beam along +x on a mirror at 60 degrees leaves at 120 degrees"""
    k = KINDS[kind]
    c, s = math.cos(math.radians(60)), math.sin(math.radians(60))
    body = line("beam", 10, 20, 30, 20, k, "optics:beam") + line(
        "mirror", 60 - 8 * c, 20 - 8 * s, 60 + 8 * c, 20 + 8 * s, k, "optics:mirror"
    )
    root, err = run(Raytracing(), document(kind, body), "--id=layer1")
    assert err == ""
    (beam,) = beams(root, k)
    assert beam[0] == pytest.approx((30, 20), abs=1e-3)
    assert beam[1] == pytest.approx((60, 20), abs=1e-3)
    assert angle(beam[1], beam[2]) == pytest.approx(120, abs=1e-3)


@pytest.mark.parametrize("kind", KINDS)
def test_beam_splitter(kind):
    """A 45 degree splitter: one beam goes on, one turns by 90 degrees"""
    k = KINDS[kind]
    body = line("beam", 10, 100, 25, 100, k, "optics:beam") + line(
        "split", 45, 95, 55, 105, k, "optics:beam_splitter"
    )
    root, _ = run(Raytracing(), document(kind, body), "--id=layer1")
    turns = sorted(round(angle(b[1], b[2]), 3) for b in beams(root, k))
    assert turns == [0, 90]


def test_beams_without_viewbox():
    """A px document without viewBox had a zero size border: no beams"""
    body = line("beam", 10, 20, 30, 20, KINDS["px"], "optics:beam")
    root, _ = run(Raytracing(), document("px", body), "--id=layer1")
    (beam,) = beams(root, KINDS["px"])
    assert beam[-1][0] == pytest.approx(200, abs=1e-3)


def test_viewbox_with_origin():
    """viewBox="10 20 200 120": the border is at x = 210, not 200"""
    svg = (
        f'<svg {NS} width="200mm" height="120mm" viewBox="10 20 200 120">'
        '<g id="layer1" inkscape:groupmode="layer">'
        + line("beam", 20, 50, 40, 50, 1, "optics:beam")
        + "</g></svg>"
    )
    root, _ = run(Raytracing(), svg, "--id=layer1")
    (beam,) = beams(root)
    assert beam[-1][0] == pytest.approx(210, abs=1e-3)


@pytest.mark.parametrize("kind", KINDS)
def test_transformed_layer(kind):
    """The beams are drawn where the beam element is, in a moved layer"""
    k = KINDS[kind]
    c, s = math.cos(math.radians(60)), math.sin(math.radians(60))
    body = line("beam", 10, 20, 30, 20, k, "optics:beam") + line(
        "mirror", 60 - 8 * c, 20 - 8 * s, 60 + 8 * c, 20 + 8 * s, k, "optics:mirror"
    )
    svg = document(kind, body, layer_transform=f"translate({5 * k},{7 * k})")
    root, _ = run(Raytracing(), svg, "--id=layer1")
    (beam,) = beams(root, k)
    assert beam[0] == pytest.approx((35, 27), abs=1e-3)
    assert beam[1] == pytest.approx((65, 27), abs=1e-3)
    assert angle(beam[1], beam[2]) == pytest.approx(120, abs=1e-3)


def test_clone_of_beam():
    """A clone of a beam emits a beam from where the clone is"""
    body = (
        line("beam", 10, 20, 30, 20, 1, "optics:beam", "fill:none;stroke:#00ff00")
        + '<use id="clone" xlink:href="#beam" transform="translate(0,40)"/>'
    )
    root, err = run(Raytracing(), document("mm", body), "--id=layer1")
    assert "not inside a layer" not in err
    starts = sorted(b[0] for b in beams(root))
    assert starts == [pytest.approx((30, 20)), pytest.approx((30, 60))]
    for layer in root.iter():
        if isinstance(layer, inkex.Layer) and layer.label == "generated_beams":
            for path in layer:
                assert path.style.get("stroke") == "#00ff00"


def make_lens(kind, f, lens_type, edge=2):
    svg = document(kind, "", width=300)
    root, err = run(
        Lens(),
        svg,
        f"--focal_length={f}",
        "--focal_length_unit=mm",
        "--diameter=20",
        "--diameter_unit=mm",
        f"--edge_thickness={edge}",
        "--edge_thickness_unit=mm",
        f"--lens_type={lens_type}",
    )
    assert err == ""
    (lens,) = [p for p in root.iter() if isinstance(p, inkex.PathElement)]
    return lens.get("d")


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize(
    "f,lens_type,edge",
    [(50, "bi_con", 2), (-50, "bi_con", 2), (50, "plano_con", 2), (-50, "plano_con", 4)],
)
def test_lens_focal_length(kind, f, lens_type, edge):
    """Paraxial rays through a generated lens focus at its focal length

    The effective focal length is h / tan(exit angle). The biconvex and
    biconcave lenses used the edge thickness where the thick lens equation
    needs the centre thickness, which put f = 50 mm at 50.33 mm.
    """
    k = KINDS[kind]
    d = make_lens(kind, f, lens_type, edge)
    body = line("beam", 20, 60.2, 40, 60.2, k, "optics:beam") + (
        f'<path id="lens" transform="translate({150 * k},{60 * k})" d="{d}">'
        "<desc>optics:glass:1.5168</desc></path>"
    )
    root, _ = run(Raytracing(), document(kind, body, width=300), "--id=layer1")
    (beam,) = beams(root, k)
    (x1, y1), (x2, y2) = beam[-2], beam[-1]
    efl = -0.2 / ((y2 - y1) / (x2 - x1))
    assert efl == pytest.approx(f, rel=2e-3)


@pytest.mark.parametrize("value", ["none", "None", "beam", "Beam", "glass"])
def test_set_material_values(value):
    """The .inx passes untranslated values; the old English labels still work"""
    body = line("obj", 10, 20, 30, 20, 1, "")
    root, err = run(
        SetMaterial(), document("mm", body), "--id=obj", f"--optical_material={value}"
    )
    desc = root.getElementById("obj").desc or ""
    expected = {"none": "", "beam": "optics:beam", "glass": "optics:glass:1.5168"}
    assert desc.strip() == expected[value.lower()]


def test_set_material_inx_has_values():
    """Option labels get translated by Inkscape, values do not (issue #13)"""
    root = inkex.load_svg(os.path.join(INX, "set_material.inx")).getroot()
    options = [e for e in root.iter() if str(e.tag).endswith("option")]
    assert options
    assert all(o.get("value") for o in options)


@pytest.mark.parametrize("kind", KINDS)
def test_lens_stroke_is_half_a_point(kind):
    """The lens outline is 0.5 pt on paper in every document (a bare
    "0.5pt" in CSS was 0.67 mm in a mm document)"""
    root, err = run(Lens(), document(kind, "", width=300))
    assert err == ""
    (lens,) = [p for p in root.iter() if isinstance(p, inkex.PathElement)]
    width = float(lens.style["stroke-width"])
    assert width / KINDS[kind] == pytest.approx(0.5 * 25.4 / 72, rel=1e-4)


@pytest.mark.parametrize("name", ["lens.inx", "render.inx", "set_material.inx"])
def test_inx_is_inkscape_1_format(name):
    """No pre-1.0 enum params, <item>s or translatable _name tags"""
    root = inkex.load_svg(os.path.join(INX, name)).getroot()
    assert root.tag == "{http://www.inkscape.org/namespace/inkscape/extension}inkscape-extension"
    for e in root.iter():
        tag = str(e.tag).split("}")[-1]
        assert tag not in ("item", "_name") and not tag.startswith("_")
        assert e.get("type") != "enum"
        assert "_name" not in e.attrib
