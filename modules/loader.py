from __future__ import annotations

from pathlib import Path
import pandas as pd
import tomllib

'''
Module containing all loading routines.
'''

def load_single_thermo(path_dat: Path) -> pd.DataFrame:
    """
    Load one thermo table and merge metadata into dataframe columns.
    """

    path_toml = path_dat.with_suffix(".toml")

    # -----------------------------
    # Read metadata
    # -----------------------------
    with open(path_toml, "rb") as f:
        metadata = tomllib.load(f)

    # delimiter = metadata.get("data", {}).get("delimiter", r"\s+")
    delimiter = "\t"

    # -----------------------------
    # Read table
    # -----------------------------
    df = pd.read_csv(
        path_dat,
        comment="#",
        sep=delimiter,
        engine="python",
    )

    # -----------------------------
    # Add metadata as dataframe columns
    # -----------------------------


    for section_name, section in metadata.items():
        # save source_id
        if section_name == "source_id":
            source_id = section
            df["source_id"] = source_id

        # skip non-dictionaries
        if not isinstance(section, dict):
            continue

        for key, value in section.items():

            column_name = f"{section_name}_{key}"

            if isinstance(value, list):
                df[column_name] = [value] * len(df)
            else:
                df[column_name] = value

            # useful metadata fields
            # df["table_path"] = str(path_dat)
            # df["table_name"] = path_dat.stem

    label = (
        path_dat.stem          # remove .dat
        .replace("_thermo", "") # remove suffix
        .split("_", 1)[1]       # remove source_id
    )
    df["label"] = label
    df["entry"] = source_id+"_"+label

    return df

# def load_single_eos(path_toml: Path) -> pd.DataFrame:
#     """
#     Load one eos and merge metadata into dataframe columns.
#     """

#     # -----------------------------
#     # Read metadata
#     # -----------------------------
#     with open(path_toml, "rb") as f:
#         metadata = tomllib.load(f)

#     delimiter = metadata.get("data", {}).get("delimiter", r"\s+")

#     # -----------------------------
#     # Read table
#     # -----------------------------
#     df = pd.read_csv(
#         path_toml,
#         comment="#",
#         sep=delimiter,
#         engine="python",
#     )

#     # -----------------------------
#     # Add metadata as dataframe columns
#     # -----------------------------

#     for section_name, section in metadata.items():
#         # save source_id
#         if section_name == "source_id":
#             source_id = section
#             df["source_id"] = source_id

#         # skip non-dictionaries
#         if not isinstance(section, dict):
#             continue

#         for key, value in section.items():

#             column_name = f"{section_name}_{key}"

#             df[column_name] = value


#     label = (
#         path_toml.stem          # remove .dat
#         .replace("_eos", "") # remove suffix
#         .split("_", 1)[1]       # remove source_id
#     )
#     df["label"] = label
#     df["entry"] = source_id+"_"+label

#     return df



def load_thermo(dir_data, verbose=0) -> pd.DataFrame:
    """
    Scan all folders recursively and merge thermo tables.
    """

    dir_data = Path(dir_data)

    dfs = []

    for path_dat in dir_data.rglob("*_thermo.dat"):
        # skip folders and files starting with _
        if path_dat.parts[1].startswith("_") or path_dat.parts[2].startswith("_"):
            continue

        try:
            df = load_single_thermo(path_dat)
            dfs.append(df)

            if verbose==1: print(f"Loaded thermo-data file: {path_dat}")

        except Exception as e:
            df = load_single_thermo(path_dat)
            print(path_dat)
            print(df)
            print(f"Failed loading {path_dat}")
            print(e)

    if not dfs or len(dfs) == 0:
        return pd.DataFrame()

    return pd.concat(dfs, ignore_index=True)

def load_eos(dir_data, verbose=0):
    """
    Scan all folders recursively and merge information about eos.
    """

    dir_data = Path(dir_data)

    rows = []

    for path_dat in dir_data.rglob("*_eos.toml"):
        # skip folders and files starting with _
        if path_dat.parts[1].startswith("_") or path_dat.parts[2].startswith("_"):
            continue

        try:
            with open(path_dat,"rb") as f:
                meta = tomllib.load(f)

            if verbose==1: print(f"Loaded EOS file: {path_dat}")

        except Exception as e:
            print(f"Failed loading {path_dat}")
            print(e)

        row = {}

        for section, content in meta.items():
            # save source_id
            if section == "source_id":
                source_id = content
                row["source_id"] = source_id

            if not isinstance(content,dict):
                continue

            for key, value in content.items():

                column_name = f"{section}_{key}"

                row[column_name] = value

        row["source_file"] = (path_dat.name)

        label = (
            path_dat.stem          # remove .dat
            .replace("_eos", "") # remove suffix
            .split("_", 1)[1]       # remove source_id
        )
        row["label"] = label
        row["entry"] = row["source_id"]+"_"+label

        rows.append(row)

    return pd.DataFrame(rows)


def load_sources(dir_data, verbose=0):
    """
    Scan all folders recursively and merge information about sources.
    """

    dir_data = Path(dir_data)

    rows = []

    for path_dat in Path(dir_data).rglob("*_source.toml"):
        # skip folders and files starting with _
        if path_dat.parts[1].startswith("_") or path_dat.parts[2].startswith("_"):
            continue

        try:
            with open(path_dat,"rb") as f:
                meta = tomllib.load(f)

            if verbose==1: print(f"Loaded source file: {path_dat}")

        except Exception as e:
            print(f"Failed loading {path_dat}")
            print(e)

        row = {}

        # for section, content in meta.items():
        #     if not isinstance(content,dict):
        #         continue

        #     for key, value in content.items():
        #         row[f"{section}_{key}"] = value

        for key, value in meta.items():
            row[f"{key}"] = value

        row["source_file"] = (path_dat.name)

        rows.append(row)



    return pd.DataFrame(rows)