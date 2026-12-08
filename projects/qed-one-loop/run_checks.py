from _verification import *

def check():
    import numpy as np
    pkg=ROOT/'source/v06';sys.path.insert(0,str(pkg))
    from src.full_one_loop_transverse_vertex import OneLoopKinematics,RegulatorSpec,QuadratureSpec,compute_one_loop_vertex
    from src.transverse_hodge_bridge import transverse_hodge_bridge_certificate
    archived=read(pkg/'results/full_one_loop_transverse_vertex_certificate.json')
    kin=OneLoopKinematics(**archived['kinematics']);reg=RegulatorSpec(**archived['regulator'])
    quad=QuadratureSpec(**{k:v for k,v in archived['quadrature'].items() if k!='point_count'})
    result=compute_one_loop_vertex(kin,reg,quad)
    bridge=transverse_hodge_bridge_certificate(result.gamma_euclidean,*kin.arrays(),kin.mass,representation_trials=4)
    metrics=result.metrics
    assert metrics['quadrature_points']==38016 and metrics['basis_rank']==8
    assert metrics['full_ward_residual']<1e-12 and metrics['transverse_residual']<1e-8
    assert metrics['tensor_reconstruction_relative']<1e-5
    assert bridge['full_lorentz_spinor_rank']==8 and bridge['directed_anchor_transfer_rank']==7
    assert bridge['combined_diagonal_and_transfer_rank']==8
    save(OUT/'one_loop_recompute.json',{'metrics':metrics,'bridge':bridge})
    return {'fresh_one_loop':metrics,'fresh_bridge':bridge,'scope':'Jedna pełna kwadratura 38 016 punktów i cztery zmiany bazy. Nie powtórzono całej kampanii zbieżności/regulatorów ani holdoutu zeta. Warstwa zeta ma w archiwum wynik negatywny.'}

if __name__=='__main__':finish(check)
