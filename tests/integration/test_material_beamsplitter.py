from inkex.tester import ComparisonMixin, TestCase

from inkscape_raytracing.render import Raytracing


class BeamSplitterTest(ComparisonMixin, TestCase):
    effect_class = type("beamsplitter_test", (Raytracing,), {})
    effect_name = "test_material_beamsplitter"  # names the refs files
    compare_file = 'svg/beamsplitter.svg'
    comparisons = [
            ('--id=layer1',),
    ]
