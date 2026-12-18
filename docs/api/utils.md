<a id="utils"></a>

# Utils

<a id="module-loretex.utils.io"></a>

<a id="input-and-output"></a>

## Input and Output

Module: loretex.utils.io

Utility functions for file and I/O operations.

<a id="loretex.utils.io.load_yaml_spec"></a>

### loretex.utils.io.load_yaml_spec(path)

Load and formats YAML specification file as a dictionary.

* **Parameters:**
  **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path to the YAML file.
* **Returns:**
  Contents of the YAML file as a dictionary.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="loretex.utils.io.ensure_output_dir"></a>

### loretex.utils.io.ensure_output_dir(path)

Ensure that the specified output directory exists, creating it if necessary.

* **Parameters:**
  **path** (*Path*) – Path to the output directory.
