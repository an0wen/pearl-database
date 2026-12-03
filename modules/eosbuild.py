"""Bind isothermal reference equations to the parameters of each EOS entry."""

from inspect import Parameter, signature
from math import isfinite
from numbers import Real

import numpy as np
import pandas as pd

from .eoslist import REFERENCE_EOS


def _normalized(value):
    return value.strip().casefold() if isinstance(value, str) else ""


def _finite_number(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def reference_volume(row, representation):
    """Read the reference volume on the representation's volume basis."""
    if representation == "pvmolt":
        molar_volume = row.get("parameters_Vmol_0")
        if not (pd.api.types.is_scalar(molar_volume) and pd.isna(molar_volume)):
            return molar_volume
    return row.get("parameters_V_0")


def _build_reference(row):
    representation = _normalized(row.get("description_representation"))
    name = _normalized(row.get("description_cold_type"))
    # Accept common spellings of AP2 without conflating other Holzapfel forms.
    if name in {"ap2", "holzapfel ap2"}:
        name = "holzapfelap2"
    equation = REFERENCE_EOS.get(representation, {}).get(name)
    if equation is None:
        return None

    parameters = {}
    for name, parameter in signature(equation).parameters.items():
        if parameter.kind != Parameter.KEYWORD_ONLY:
            continue
        value = (
            reference_volume(row, representation)
            if name == "V_0"
            else row.get(f"parameters_{name}")
        )
        if pd.api.types.is_scalar(value) and pd.isna(value):
            if parameter.default is Parameter.empty:
                return None
            continue
        if not _finite_number(value):
            return None
        if name in {"V_0", "rho_0", "K_0"} and value <= 0:
            return None
        parameters[name] = value

    reference_temperature = row.get("parameters_T_0")
    if not _finite_number(reference_temperature):
        reference_temperature = None

    def pressure(state, t=None):
        """Return reference pressure in Pa for the entry's representation."""
        result = equation(state, **parameters)
        if t is None or reference_temperature is None:
            return result
        masked = np.where(np.asarray(t) == reference_temperature, result, np.nan)
        return masked.item() if masked.ndim == 0 else masked

    return pressure


def build_eos_functions(df_eos):
    """Populate df_eos.eos_function in place, leaving unsupported rows as None.

    Each callable takes volume in m³ (pvt), molar volume in m³/mol (pvmolt),
    or density in kg/m³ (prhot), and an optional temperature in K. The molar
    representation prefers Vmol_0 and also accepts V_0 in m³/mol.
    Omitting temperature evaluates the reference curve. If T_0 is supplied,
    other temperatures return NaN.
    """
    functions = [_build_reference(row) for row in df_eos.to_dict("records")]
    df_eos["eos_function"] = pd.Series(functions, index=df_eos.index, dtype=object)
