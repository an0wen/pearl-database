"""Isothermal reference pressure equations.

The volume equations use the dimensionless ratio v / V_0. The pvt and
pvmolt representations share these equations, using m³ and m³/mol,
respectively, for both volumes. The prhot representation uses density in
kg/m³. All equations return pressure in Pa and accept NumPy arrays.
Temperature is accepted for a common calling convention. These reference
equations have no temperature-dependent term.
"""

import numpy as np


def bm2_pvt(v, t=None, *, V_0, K_0, P_0=0.0):
    return _birch_murnaghan(np.asarray(v) / V_0, K_0, P_0)


def bm2_prhot(rho, t=None, *, rho_0, K_0, P_0=0.0):
    return _birch_murnaghan(rho_0 / np.asarray(rho), K_0, P_0)


def bm3_pvt(v, t=None, *, V_0, K_0, K_0_prime, P_0=0.0):
    return _birch_murnaghan(np.asarray(v) / V_0, K_0, P_0, K_0_prime)


def bm3_prhot(rho, t=None, *, rho_0, K_0, K_0_prime, P_0=0.0):
    return _birch_murnaghan(rho_0 / np.asarray(rho), K_0, P_0, K_0_prime)


def bm4_pvt(v, t=None, *, V_0, K_0, K_0_prime, K_0_prime_prime, P_0=0.0):
    return _birch_murnaghan(
        np.asarray(v) / V_0, K_0, P_0, K_0_prime, K_0_prime_prime
    )


def bm4_prhot(rho, t=None, *, rho_0, K_0, K_0_prime, K_0_prime_prime, P_0=0.0):
    return _birch_murnaghan(
        rho_0 / np.asarray(rho), K_0, P_0, K_0_prime, K_0_prime_prime
    )


def _birch_murnaghan(volume_ratio, K_0, P_0, K_0_prime=4.0, K_0_prime_prime=None):
    inverse_stretch_squared = volume_ratio ** (-2.0 / 3.0)
    strain = 0.5 * (inverse_stretch_squared - 1.0)
    correction = 1.0 + 1.5 * (K_0_prime - 4.0) * strain
    if K_0_prime_prime is not None:
        correction += 1.5 * (
            K_0 * K_0_prime_prime + K_0_prime * (K_0_prime - 7.0) + 143.0 / 9.0
        ) * strain**2
    return P_0 + 3.0 * K_0 * strain * inverse_stretch_squared**2.5 * correction


def vinet_pvt(v, t=None, *, V_0, K_0, K_0_prime, P_0=0.0):
    return _vinet(np.asarray(v) / V_0, K_0, K_0_prime, P_0)


def vinet_prhot(rho, t=None, *, rho_0, K_0, K_0_prime, P_0=0.0):
    return _vinet(rho_0 / np.asarray(rho), K_0, K_0_prime, P_0)


def _vinet(volume_ratio, K_0, K_0_prime, P_0):
    stretch = np.cbrt(volume_ratio)
    compression = 1.0 - stretch
    return P_0 + 3.0 * K_0 * compression / stretch**2 * np.exp(
        1.5 * (K_0_prime - 1.0) * compression
    )


def holzapfelap2_pvt(v, t=None, *, V_0, K_0, c_0, c_2, P_0=0.0):
    return _holzapfelap2(np.asarray(v) / V_0, K_0, c_0, c_2, P_0)


def holzapfelap2_prhot(rho, t=None, *, rho_0, K_0, c_0, c_2, P_0=0.0):
    return _holzapfelap2(rho_0 / np.asarray(rho), K_0, c_0, c_2, P_0)


def _holzapfelap2(volume_ratio, K_0, c_0, c_2, P_0):
    stretch = np.cbrt(volume_ratio)
    compression = 1.0 - stretch
    return (
        P_0
        + 3.0 * K_0 * compression / stretch**5
        * (1.0 + c_2 * stretch * compression)
        * np.exp(c_0 * compression)
    )


_VOLUME_EOS = {
    "bm2": bm2_pvt,
    "bm3": bm3_pvt,
    "bm4": bm4_pvt,
    "vinet": vinet_pvt,
    "holzapfelap2": holzapfelap2_pvt,
}

REFERENCE_EOS = {
    "pvt": _VOLUME_EOS,
    "pvmolt": _VOLUME_EOS,
    "prhot": {
        "bm2": bm2_prhot,
        "bm3": bm3_prhot,
        "bm4": bm4_prhot,
        "vinet": vinet_prhot,
        "holzapfelap2": holzapfelap2_prhot,
    },
}
