from pearl import PEARL

# main program
def main():

    db = PEARL("./data")

    db.summary()

    print()

    print("Available formulas:")
    print(db.unique("science_formula"))

    print()

    iron_db = db.filter(
        field="formula",
        contains="Fe",
    )

    print(iron_db.df.head())


if __name__ == "__main__":
    main()