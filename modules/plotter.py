"""Plot thermo data and EOS reference curves."""

from __future__ import annotations

from numbers import Real

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

from .eosbuild import reference_volume


THERMO_COLUMNS = ("rho[kg/m^3]", "P[Pa]", "T[K]", "entry")
MARKERS = ("o", "s", "^", "D", "v", "P", "X", "*", "<", ">")
AVOGADRO = 6.02214076e23


def _entries(frame):
    if "entry" not in frame:
        return []
    return sorted(frame["entry"].dropna().unique())


def _within_entry_limit(count):
    print(f"Found {count} entries")
    if count > 10:
        print("ERROR: More than 10 entries.\nAborting to avoid unreadable plot.")
        return False
    return True


def _scatter_thermo(fig, ax, df_thermo, entries):
    if not entries:
        return

    norm = mcolors.Normalize(vmin=df_thermo["T[K]"].min(), vmax=df_thermo["T[K]"].max())
    for marker, entry in zip(MARKERS, entries):
        sub = df_thermo[df_thermo["entry"] == entry]
        scatter = ax.scatter(
            sub["rho[kg/m^3]"],
            sub["P[Pa]"] * 1e-9,
            c=sub["T[K]"],
            norm=norm,
            marker=marker,
            s=40,
            alpha=0.8,
            label=entry,
        )
    fig.colorbar(scatter, ax=ax, label=r"$T$ [K]")


def _finish_rhopt(fig, ax, plt_show):
    ax.set_xlabel(r"$\rho$ [kg/m$^3$]")
    ax.set_ylabel(r"$P$ [GPa]")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.legend(title="Entry", fontsize=8)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    if plt_show:
        plt.show()
    return fig, ax


def plot_thermo_rhopt(df_thermo, plt_show=True):
    missing = [column for column in THERMO_COLUMNS if column not in df_thermo]
    if missing:
        print(f"Missing required columns: {missing}")
        return

    entries = _entries(df_thermo)
    if not _within_entry_limit(len(entries)) or not entries:
        return

    fig, ax = plt.subplots(figsize=(8, 6))
    _scatter_thermo(fig, ax, df_thermo, entries)
    _finish_rhopt(fig, ax, plt_show)


def _positive(value):
    return isinstance(value, Real) and np.isfinite(value) and value > 0


def _density_range(row, thermo, molar_mass):
    lower = row.get("validity_min_rho")
    upper = row.get("validity_max_rho")
    if _positive(molar_mass):
        min_volume = row.get("validity_min_v")
        max_volume = row.get("validity_max_v")
        if not _positive(lower) and _positive(max_volume):
            lower = molar_mass / max_volume
        if not _positive(upper) and _positive(min_volume):
            upper = molar_mass / min_volume

    if thermo is not None and not (_positive(lower) and _positive(upper)):
        densities = thermo[thermo.map(_positive)]
        if not _positive(lower):
            lower = densities.min()
        if not _positive(upper):
            upper = densities.max()
    if _positive(lower) and _positive(upper) and lower < upper:
        return np.geomspace(lower, upper, 256)


def _eos_curve(row, densities):
    equation = row.get("eos_function")
    if not callable(equation):
        return

    representation = row.get("description_representation")
    if not isinstance(representation, str):
        return
    representation = representation.strip().casefold()
    if representation not in {"pvt", "pvmolt", "prhot"}:
        return

    volume = reference_volume(row, representation)
    density = row.get("parameters_rho_0")
    reference_mass = volume * density if _positive(volume) and _positive(density) else None
    molar_mass = row.get("parameters_molar_mass")
    volume_mass = None
    if representation == "pvt":
        formula_units = row.get("parameters_Z_formula_units_per_cell")
        if _positive(molar_mass) and _positive(formula_units):
            volume_mass = molar_mass * formula_units / AVOGADRO
        else:
            volume_mass = reference_mass
    elif representation == "pvmolt":
        if not _positive(molar_mass):
            molar_mass = reference_mass
        volume_mass = molar_mass

    if representation != "prhot" and not _positive(volume_mass):
        return

    rho = _density_range(row, densities, molar_mass)
    if rho is None:
        return

    state = rho if representation == "prhot" else volume_mass / rho
    pressure = equation(state) * 1e-9
    valid = np.isfinite(pressure) & (pressure > 0)
    if valid.any():
        return rho, np.where(valid, pressure, np.nan)


def plot_rhopt(database, plt_show=True):
    """Plot thermo data and EOS references together and return (fig, ax).

    Count distinct entry IDs in each table toward the combined cap of ten.
    Use the reported density or molar-volume bounds, with matching thermo
    densities as a fallback. Volume curves require mass on the volume basis:
    kg for pvt and kg/mol for pvmolt.
    """
    thermo = database.df_thermo
    eos = database.df_eos
    thermo_entries = _entries(thermo)
    eos_entries = _entries(eos)
    if not _within_entry_limit(len(thermo_entries) + len(eos_entries)):
        return

    has_thermo = all(column in thermo for column in THERMO_COLUMNS)
    if has_thermo:
        densities_by_entry = {
            entry: group["rho[kg/m^3]"] for entry, group in thermo.groupby("entry")
        }
    else:
        thermo_entries = []
        densities_by_entry = {}

    curves = []
    if eos_entries and "eos_function" in eos:
        for row in eos.sort_values("entry").to_dict("records"):
            entry = row["entry"]
            if entry not in eos_entries:
                continue
            curve = _eos_curve(row, densities_by_entry.get(entry))
            if curve is not None:
                curves.append((entry, curve))

    if not thermo_entries and not curves:
        return

    fig, ax = plt.subplots(figsize=(8, 6))
    _scatter_thermo(fig, ax, thermo, thermo_entries)
    for entry, (rho, pressure) in curves:
        ax.plot(rho, pressure, label=f"{entry} (EOS)", zorder=3)

    return _finish_rhopt(fig, ax, plt_show)
