from pytest import approx

from inkscape_raytracing.raytracing.geometry.cubic_bezier import cubic_real_roots


def test_cubic_real_roots():
    def roots_set(a0, a1, a2, a3):
        return set(cubic_real_roots(a0, a1, a2, a3))

    # true cubic
    assert sorted(roots_set(-12, 22, -12, 2)) == approx(sorted({1, 2, 3}))
    assert sorted(roots_set(-0, 1, -2, 1)) == approx(sorted({0, 1}))
    assert sorted(roots_set(-8, 0, 0, 1)) == approx(sorted({2}))
    assert sorted(roots_set(1, 2, 0, 1)) == approx(sorted({-0.453398}))
    assert sorted(roots_set(0, 0, 0, 1)) == approx(sorted({0}))
    assert sorted(roots_set(-1, 3, -3, 1)) == approx(sorted({1}))
    # quadratic
    assert sorted(roots_set(1, -2, 1, 0)) == approx(sorted({1}))
    assert sorted(roots_set(-1, 0, 1, 0)) == approx(sorted({1, -1}))
    assert roots_set(1, 0, 1, 0) == set()
    # linear
    assert sorted(roots_set(1, 2, 0, 0)) == approx(sorted({-0.5}))
    assert roots_set(1, 0, 0, 0) == set()
    assert roots_set(0, 0, 0, 0) == set()
