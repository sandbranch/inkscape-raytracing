from inkex.tester import ComparisonMixin, TestCase

from inkscape_raytracing.render import Raytracing


class GlassTest(ComparisonMixin, TestCase):
    effect_class = type("glass_test", (Raytracing,), {})
    effect_name = "test_material_glass"  # names the refs files
    compare_file = 'svg/glass.svg'
    comparisons = [
            ('--id=layer1',),
    ]
