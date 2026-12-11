# Thermodynamic database of material properties

<img height="200" alt="PEARL_logo_Fran" src="https://github.com/user-attachments/assets/158d5053-e398-4e48-8a59-655de048b543" />

This repository is the *backend* of the thermodynamic database of material properties for planetary modelling. The *frontend* is our collaboration website, which you can find here:
1. PEARL website: [https://pearl-database-demo.onrender.com](https://pearl-database-demo.onrender.com)
2. About PEARL: [https://pearl-database-demo.onrender.com/about/](https://pearl-database-demo.onrender.com/about/)
3. PEARL's team: [https://pearl-database-demo.onrender.com/team/](https://pearl-database-demo.onrender.com/team/)

The purpose of the database is to collect **thermodynamic properties of materials** and **equations of state (EOS)** that exist in the literature.

This repository serves 3 purposes:
- store thermodynamic properties and equations of state (EOS)
- provide users quick access to the available/existing data
- create a structure that can easily be injected in our *frontend* website

# Contents of the repository

- [data](data/) contains the data that constitutes the database.
- [modules](modules/) contains scripts and modules used to handle the database (in `data/`).
- [output](output/) contains figures and tables generated using the modules.
- [tests](tests/) contains test scripts, useful when adding new entries to verify it is loaded as intended.
- [scripts](scripts/) contains standalone scripts used to perform additional checks and build parts of the repository.
- [docs](docs/) contains the documentation: [https://pearl-database.github.io/pearl-database/](https://pearl-database.github.io/pearl-database/).
- [schemas](schemas/) contains reference information on properties of entries.

# How to use this database

1. Go to the `data` folder to manually navigate through the contents of the database. 
2. Check the [PEARL demo notebook](https://github.com/PEARL-Database/pearl-database/blob/main/PEARL_demo.ipynb) to see an example of usage.

# How to add more data

To add new entries, there are 3 ways, ordered by preference:

1. **With a Pull Request (PR)**: fork the repository, add new entries (based on templates), verify by running tests, once ready open a PR. The PR will be reviewed and ingested in the database.
2. **Using the entry generation tool**: go to [https://pearl-database.github.io/pearl-database/contribute/](https://pearl-database.github.io/pearl-database/contribute/) to generate the TOML files, then submit all files (TOML, data, scripts) to our [entry submission form](https://docs.google.com/forms/d/e/1FAIpQLScR4fNirf2lpNXJzT7LR9QnPyNEUe-cHPtKRDgcdf-fwbU4jA/viewform?usp=header) or by [email to us](thepearldatabase@gmail.com).
3. **Using the content request form** (least preferred): if you want to contribute to PEARL but unsure how to proceed, you can send us a [content request](https://docs.google.com/forms/d/e/1FAIpQLSftstLjyRFI_QHUJcg1xsdBVSfIpkdVIdQBl1ou_xs0jy_R4Q/viewform?usp=header), and we will do our best to assist you. Leaving your email adress will allow us to follow-up with your request and make the process more efficient.


# All contributions are welcome

We welcome all forms of contributions: adding more data, reviewing existing data, adding new features, and overall any improvements to this repository.

See the [contributor guide](CONTRIBUTING.md) for local setup, template generation, documentation builds, and checks to run before opening a pull request.

# Credits

We are working on our first official release of the PEARL database. In the meantime, if you used PEARL (frontend or backend) please include the following in your acknowledgements:
```
This work has benefitted from the PEARL database (https://github.com/PEARL-Database/pearl-database).
```
