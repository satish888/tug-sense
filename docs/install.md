# Install

tug-sense needs Python 3.10 or newer. It depends only on NumPy, SciPy, and pandas.

## From PyPI

```bash
pip install tug-sense
```

## From conda-forge

Once the conda-forge package is available:

```bash
conda install -c conda-forge tug-sense
```

## From source

```bash
git clone https://github.com/satish888/tug-sense.git
cd tug-sense
pip install -e ".[dev]"
pytest
```

## Check the install

```bash
tug-sense demo
```

This scores a synthetic trial with known timing and prints the result.
