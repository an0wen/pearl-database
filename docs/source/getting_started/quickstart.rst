Quickstart
==========

This page describes the main commands that exist to manipulate PEARL.

Demo notebook
-------------

Checkout the `PEARL demo notebook <https://github.com/an0wen/pearl-database/blob/main/PEARL_demo.ipynb>`_ to see a quick example of how to use the PEARL database.


Load the database
-----------------

Import the database class, and load the data::

    from modules import PEARL
    from modules.functions import *
    database = PEARL("./data",verbose=0)

This structure ensures that if you modify the data files (new entry, or update to an entry), you can re-load the data without having to reload the whole module. The parameter ``verbose`` can be 0 (minimal output) or 1 (each loaded file prints a message).


Structure of a PEARL
--------------------

In the PEARL object, data is stored in 3 pandas dataframes:

- ``database.df_source`` is a pandas dataframe containing information about all sources.
- ``database.df_thermo`` is a pandas dataframe containing all available thermodynamic points accross the database, where  the column `entry` determines which entry the point belongs to.
- ``database.df_eos`` is a pandas dataframe containing all available EOS in the database.

For example, one can inspect the contents of the thermodynamic data dataframe::

    import pandas as pd
    # print just the P-rho-T-entry info
    print(database.df_thermo[["P[Pa]","rho[kg/m^3]","T[K]","entry"]])

This will show the following::

                 P[Pa]  rho[kg/m^3]   T[K]                   entry
    0     1.260000e+09      1372.60  300.7      bezacier2014_icevi
    1     1.290000e+09      1375.14  300.6      bezacier2014_icevi
    2     1.340000e+09      1378.65  300.7      bezacier2014_icevi
    3     1.380000e+09      1381.53  300.5      bezacier2014_icevi
    4     1.380000e+09      1381.38  300.7      bezacier2014_icevi
    ...            ...          ...    ...                     ...
    2195  1.236000e+12     19450.00    NaN  smith2018_fe-isentrope
    2196  1.273000e+12     19600.00    NaN  smith2018_fe-isentrope
    2197  1.312000e+12     19760.00    NaN  smith2018_fe-isentrope
    2198  1.350000e+12     19910.00    NaN  smith2018_fe-isentrope
    2199  1.374000e+12     20000.00    NaN  smith2018_fe-isentrope

    [2200 rows x 4 columns]

Print information
-----------------

For convenience, several quick-print functions were defined.

For example, ``database.summary_thermo()`` prints a summary of existing entries in the following format::

    PEARL summary thermo
    --------------------------
    Rows   : 2200
    Columns: 110
    --------------------------
    benedict2014 (C)
    bezacier2014 (H2O)
    caracas2024 (NaCa2Al3Fe4Mg30Si24O65)
    dorogokupets2015 (Mg2SiO4)
    dorogokupets2015 (MgSiO3)
    fischer2011 (FeO)
    grande2022 (H2O)
    [...]

Another example is ``database.print_species_thermo()``, which groups information by species::

    Species in thermo database
    --------------------------

    carbon
    - C : benedict2014

    iron
    - Fe : hakim2018
    - Fe : miozzi2020
    - Fe : smith2018

    iron oxide
    - FeO : fischer2011

    iron-oxygen alloy
    - Fe_{x}O_{y} : xie2025

    iron-silicon alloy
    - Fe0.85Si0.15 : wicks2018
    - Fe0.93Si0.07 : wicks2018
    [...]

The method ``database.show_unique_eos()`` prints all available EOS::

    index  entry
      0  bezacier2014_icevi
      1  bezacier2014_icevii
      2  musella2019_b2mgo
      3  wicks2018_fe15si
      4  wicks2018_fe7si
      5  luodeng2025_liquidmgsio3
      6  haldemann2020_aqua
      7  dorogokupets2015_wadsleyite
      8  dorogokupets2015_akimotoite
      9  dorogokupets2015_ringwoodite
      [...]



Filtering
---------

A special method was defined to filter the PEARL object. For details, see :doc:`Filtering the database </api/filter>`.

The filter options are applied to both the EOS and thermodynamic tables. Then, the source table keeps the references based on the retained rows.

Each filtering returns a copy of the original PEARL object, so the initially loaded PEARL is not lost.

For example, this filter keeps entries whose chemical formula is exactly Fe::

    db_iron = database.filter(field="science_formula", value="Fe")

So that a quick inspection of the 3 databases using this code::

    print("Sources: ", db_iron.df_source["source_id"].unique().tolist())
    print("Thermo data: ", db_iron.df_thermo["entry"].unique().tolist())
    print("EOS: ", db_iron.df_eos["entry"].unique().tolist())

will produce the following output::

    Sources:  ['miozzi2020', 'attia2026', 'luo2024', 'dorogokupets2017', 'hakim2018', 'smith2018']
    Thermo data:  ['miozzi2020_hcpfe-lowP', 'miozzi2020_hcpfe-highP', 'hakim2018_hcpfe', 'smith2018_fe-isentrope']
    EOS:  ['miozzi2020_hcpfe', 'attia2026_Fe', 'luo2024_liquidfe', 'dorogokupets2017_bccfe', 'dorogokupets2017_hcpfe', 'dorogokupets2017_liquidfe', 'dorogokupets2017_fccfe', 'hakim2018_hcpfe', 'smith2018_hcpfe']

Output to file (work in progress)
---------------------------------

Thermodynamic data can be exported to a file.

The following command::

    db_iron.export_tsv(filename="hakim_and_miozzi")

will create ``output/hakim_and_miozzi_[YYYYMMDD].tsv`` where ``YYYYMMDD`` is a timestamps of the day the table was generated.

**Note:** Currently, the TSV exports too many fields that repeat itself, therefore we do not recommend using it yet.


Plotting
--------

The command ``db_iron.plot_rhopt()`` creates a plot of all EOS and thermo data in a P(rho) diagram, with a colorbar for T.

The plot will only run if there are less than 10 entries (EOS + thermo data) to avoid overloading the plot.

By default, the command finishes with ``plt.show()`` to display the figure. Adding the argument ``plt_show=False`` allows the user to manipulate a figure before displaying it (e.g. change axes range, log/normal scaling, save to file, etc.).


Using the EOS as a function (work in progress)
----------------------------------------------

When available, the ``"eos_function"`` of the EOS dataframe (``database.df_eos``) is a pointer to the function built from information in the toml. This function is used for plotting, but it can also be used as a standalone function.

For example, the code below::

    # Get the function
    hakim2018_hcpfe_eos = db_iron.df_eos.loc[db_iron["entry"].eq("hakim2018_hcpfe"), "eos_function"].item()
    # Calculating pressure at rho = 11,000 kg/m^3
    rho = 1.1e4
    # Convert to molar volume
    molar_mass = db_iron.df_eos.loc[db_iron["entry"].eq("hakim2018_hcpfe"),"parameters_molar_mass"]
    vmol = molar_mass/rho
    print(f"P({rho/1e3:.3f} gcc) = {hakim2018_hcpfe_eos(vmol)/1e9:.5f} GPa")

will print the following output::

    P(11.000 gcc) = 90.86812 GPa

For now, this is a bit messy, and we hope to make this easier to access and use in the future. Also, our database currently handles only a very small number of analytical EOSs, and only in their isothermal forms. This is work in progress.

