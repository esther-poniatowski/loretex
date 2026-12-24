# Installation

## Prerequisites

- Python >= 3.12
- conda (recommended) or pip

## Using pip

Loretex reads Markdown through [Merismos](https://github.com/esther-poniatowski/merismos). Merismos installs first, from its repository, at the release that Loretex pins:

```sh
pip install "merismos @ git+https://github.com/esther-poniatowski/merismos.git@d8b2396a9c4330e3d87bf1906e964bc13c58ea08"
pip install git+https://github.com/esther-poniatowski/loretex.git
```

## Using conda

The package is available on the `eresthanaconda` channel:

```sh
conda install -c eresthanaconda loretex
```

## From Source

1. Clone the repository:

   ```sh
   git clone https://github.com/esther-poniatowski/loretex.git
   ```

2. Create a dedicated environment and install:

   ```sh
   cd loretex
   conda env create -f environment.yml
   conda activate loretex
   ```
