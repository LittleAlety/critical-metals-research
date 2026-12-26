"""Conservative ORCA text parser: execution, SCF, and optimization differ."""
import re
import gzip


def read_output(path):
    """Read local raw output, or its lossless archived .gz on a fresh checkout."""
    if path.exists():
        return path.read_text(encoding="utf-8", errors="replace")
    with gzip.open(str(path)+".gz", "rt", encoding="utf-8", errors="replace") as f:
        return f.read()


def parse_orca(text):
    # Concatenated invocations must not share convergence or energy evidence.
    # Use the ORCA startup banner: internal modules can repeat Program Version.
    banners = list(re.finditer(r"(?m)^[ \t]*\*[ \t]+O[ \t]+R[ \t]+C[ \t]+A[ \t]+\*[ \t]*\r?$", text))
    if banners:
        text = text[banners[-1].start():]
    energies = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", text)
    # A final earlier convergence marker must not conceal a later failure.
    opt_ok = text.rfind("THE OPTIMIZATION HAS CONVERGED")
    opt_bad = max(text.rfind("The optimization did not converge"),
                  text.rfind("THE OPTIMIZATION HAS NOT CONVERGED"))
    scf_ok = text.rfind("SCF CONVERGED AFTER")
    scf_bad = max(text.rfind("SCF NOT CONVERGED"), text.rfind("SCF DID NOT CONVERGE"))
    # ORCA appends timing lines after its termination banner.
    normal = "ORCA TERMINATED NORMALLY" in text and "ORCA finished by error termination" not in text
    def last(pattern):
        vals = re.findall(pattern, text, re.I)
        return vals[-1] if vals else None
    return {"normal_termination": normal, "scf_converged_last_marker": scf_ok > scf_bad and scf_ok >= 0,
            "geometry_converged": opt_ok > opt_bad and opt_ok >= 0,
            "final_energy_Eh": float(energies[-1]) if energies else None,
            "n_energy_records": len(energies),
            "n_atoms_reported": last(r"Number of atoms\s*[:.]*\s+(\d+)"),
            "n_electrons_reported": last(r"Number of Electrons[^\n]*?\.{2,}\s+(\d+)"),
            "charge_reported": last(r"Total Charge[^\n]*?\.{2,}\s+(-?\d+)"),
            "multiplicity_reported": last(r"Multiplicity[^\n]*?(?:\.{2,}|:)\s+(\d+)"),
            "final_gibbs_Eh": last(r"Final Gibbs free energy\s*[:.]*\s+(-?\d+\.\d+)"),
            "frequency_count": len(re.findall(r"\d+:\s+-?\d+\.\d+\s+cm\*\*-1", text)),
            "scope": "last energy is not necessarily a converged minimum or solution free energy"}
