from inkex.tester import ComparisonMixin, TestCase
from inkex.tester.filters import CompareNumericFuzzy

from inkscape_raytracing.render import Raytracing


class MirrorTest(ComparisonMixin, TestCase):
    effect_class = type("mirror_test", (Raytracing,), {})
    effect_name = "test_material_mirror"  # names the refs files
    compare_file = "svg/mirror.svg"
    compare_filters = [CompareNumericFuzzy()]
    comparisons = [
        ("--id=layer1",),
    ]
