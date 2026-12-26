from ct_sccs.orca_audit import parse_orca

ORCA_BANNER = '                                 * O   R   C   A *\n'
COMPLETED_RUN = (ORCA_BANNER + 'Program Version 7.0.0\n'
                 'SCF CONVERGED AFTER 4 CYCLES\n'
                 'THE OPTIMIZATION HAS CONVERGED\n'
                 'FINAL SINGLE POINT ENERGY -1.0\n'
                 'ORCA TERMINATED NORMALLY\nTOTAL RUN TIME: 1 second\n')


def test_completed_then_truncated_uses_only_final_invocation():
    r = parse_orca(COMPLETED_RUN + ORCA_BANNER + 'Program Version 7.0.0\n')
    assert not r['normal_termination']
    assert not r['scf_converged_last_marker']
    assert not r['geometry_converged']
    assert r['final_energy_Eh'] is None
    assert r['n_energy_records'] == 0


def test_failed_then_completed_uses_only_final_invocation():
    failed = (ORCA_BANNER + 'SCF NOT CONVERGED\n'
              'FINAL SINGLE POINT ENERGY -2.0\n'
              'ORCA finished by error termination\n')
    r = parse_orca(failed + COMPLETED_RUN)
    assert r['normal_termination']
    assert r['scf_converged_last_marker']
    assert r['geometry_converged']
    assert r['final_energy_Eh'] == -1.0
    assert r['n_energy_records'] == 1


def test_single_completed_run_allows_internal_program_version():
    r = parse_orca(COMPLETED_RUN.replace(
        'ORCA TERMINATED NORMALLY', 'Program Version 7.0.0\nORCA TERMINATED NORMALLY'))
    assert r['normal_termination']
    assert r['scf_converged_last_marker']
    assert r['geometry_converged']
    assert r['final_energy_Eh'] == -1.0
    assert r['n_energy_records'] == 1

def test_normal_end_does_not_certify_geometry():
    r=parse_orca('SCF CONVERGED AFTER 4 CYCLES\nFINAL SINGLE POINT ENERGY -1.0\nORCA TERMINATED NORMALLY')
    assert r['normal_termination'] and r['scf_converged_last_marker'] and not r['geometry_converged']

def test_later_failure_overrides_earlier_convergence():
    r=parse_orca('THE OPTIMIZATION HAS CONVERGED\nTHE OPTIMIZATION HAS NOT CONVERGED')
    assert not r['geometry_converged']
