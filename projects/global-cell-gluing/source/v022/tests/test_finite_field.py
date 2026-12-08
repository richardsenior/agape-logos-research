from mrk_global_zeta.finite_field import PrimeExtensionField


def test_direct_counts_base_field():
    field=PrimeExtensionField(5,1)
    assert field.count_short_weierstrass_points(1,1)==9
    assert field.count_short_weierstrass_points(3,2)==5
    assert field.count_short_weierstrass_points(1,0)==4
