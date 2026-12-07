from __future__ import annotations


'''
Module containing all filtering routines.
'''



# -------------------------------------------------
# Basic filtering
# -------------------------------------------------

def filter(db_new,field,value=None,logic="equal",keep_empty=False
    ) -> "PEARL":
    """
    Return a filtered copy of the database.

    The filter applies to both the EOS and thermodynamic tables. The source
    table keeps the references associated with the retained rows.

    Parameters
    ----------
    field : str
        Column name to filter. It must exist in both tables.

    value : str, optional
        Text to match against the column values after conversion to strings.
        Supply a value when calling the method.

    logic : {'equal', 'contains', 'exclude'}, optional
        Matching rule. ``'equal'`` keeps exact matches and ``'exclude'``
        drops exact matches. Both are case-sensitive. ``'contains'`` keeps
        values that match a regular expression, ignoring case.
        The default is ``'equal'``.
        
    keep_empty : bool, optional
        Also keep rows whose field is detected as missing after conversion
        to strings. The default is False. Empty strings are treated as text.

    Returns
    -------
    PEARL
        A filtered copy. The original database remains unchanged.

    Examples
    --------
    Keep entries whose chemical formula is exactly Fe.

    .. code-block:: python

    db_iron = database.filter(field="science_formula", value="Fe")

    Exclude entries from a specific source in the filtered copy.

    .. code-block:: python

    db_iron = db_iron.filter(
        field="source_id",
        value="dorogokupets2017",
        logic="exclude",
    )
    """ 

    # Thermo
    if logic=="contains":
        mask_thermo = (
            db_new.df_thermo[field]
            .astype(str)
            .str.contains(value, case=False, na=False)
        )
    elif logic=="equal":
        mask_thermo = (
            db_new.df_thermo[field]
            .astype(str) == value
        )
    elif logic=="exclude":
        mask_thermo = ~(
            db_new.df_thermo[field]
            .astype(str) == value
        )
    else:
        print("Error: filter logic not found. Allowed values: contains, equal, exclude.")
        return db_new

    if keep_empty:
        mask_thermo_empty = db_new.df_thermo[field].astype(str).isna()
        mask_thermo = mask_thermo | mask_thermo_empty

    list_thermo_sources = db_new.df_thermo["source_id"][mask_thermo].unique().tolist()

    db_new.df_thermo = db_new.df_thermo[mask_thermo].copy()

    # EOS
    if logic=="contains":
        mask_eos = (
            db_new.df_eos[field]
            .astype(str)
            .str.contains(value, case=False, na=False)
        )
    elif logic=="equal":
        mask_eos = (
            db_new.df_eos[field]
            .astype(str) == value
        )
    elif logic=="exclude":
        mask_eos = ~(
            db_new.df_eos[field]
            .astype(str) == value
        )
    else:
        print("Error: filter logic not found. Allowed values: contains, equal, exclude.")
        return db_new

    if keep_empty:
        mask_eos_empty = db_new.df_eos[field].astype(str).isna()
        mask_eos = mask_eos | mask_eos_empty

    list_eos_sources = db_new.df_eos["source_id"][mask_eos].unique().tolist()

    db_new.df_eos = db_new.df_eos[mask_eos].copy()

    # Sources
    list_sources = list(set(list_thermo_sources + list_eos_sources))
    mask_sources = db_new.df_source['source_id'].isin(list_sources)

    db_new.df_source = db_new.df_source[mask_sources].copy()

    return db_new