Setting-up
==========

This guide describes the minimum steps required to obtain a working copy
of the PEARL backend.

Dependencies
------------

PEARL is written in Python and depends on the standard scientific
Python ecosystem. At a minimum, you will need:

* `Python <https://www.python.org/downloads/>`_ (>= 3.11)
* `pandas <https://pandas.pydata.org/>`_
* `matplotlib <https://matplotlib.org/>`_
* `tabulate <https://pypi.org/project/tabulate/>`_
* `NumPy <https://numpy.org/>`_ (already required for pandas and matplotlib)

Most scientific Python environments already satisfy these requirements,
meaning there is a high probability your python configuration is compatible
with PEARL.


Obtaining the source code
-------------------------

Clone the repository from GitHub::

    git clone https://github.com/an0wen/pearl-database

Move into the repository::

    cd pearl-database

Creating a virtual environment (recommended)
--------------------------------------------

Although optional, we strongly recommend working inside a dedicated virtual
environment. This avoids version conflicts with other Python projects.

Create a virtual environment::

    python -m venv .venv-pearl

Activate it.

- On Linux or macOS::

    source .venv-pearl/bin/activate

- On Windows::

    .venv-pearl\Scripts\activate

Install all required Python packages with::

    pip install -r requirements.txt


.. Next steps
.. ----------

.. You are now ready to work with the PEARL backend.

.. Continue with:

.. * :doc:`repository_structure`
.. * The User Guide for loading databases and manipulating data.