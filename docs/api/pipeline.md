<a id="pipeline"></a>

# Pipeline

<a id="module-loretex.pipeline.assembly"></a>

<a id="assembly"></a>

## Assembly

Document assembly utilities for generating a main LaTeX file.

<a id="loretex.pipeline.assembly.AssemblyPlan"></a>

### *class* loretex.pipeline.assembly.AssemblyPlan(output_dir, chapter_outputs, template_path, main_output, template_vars)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Plan describing how to assemble a main LaTeX document.

<a id="loretex.pipeline.assembly.AssemblyPlan.output_dir"></a>

#### output_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.pipeline.assembly.AssemblyPlan.chapter_outputs"></a>

#### chapter_outputs *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

<a id="loretex.pipeline.assembly.AssemblyPlan.template_path"></a>

#### template_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.pipeline.assembly.AssemblyPlan.main_output"></a>

#### main_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.pipeline.assembly.AssemblyPlan.template_vars"></a>

#### template_vars *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.pipeline.assembly.build_inputs"></a>

### loretex.pipeline.assembly.build_inputs(chapter_outputs, \*, main_output)

Build a sequence of input{…} lines for chapter outputs.

<a id="loretex.pipeline.assembly.render_assembly"></a>

### loretex.pipeline.assembly.render_assembly(plan)

Render an assembly plan without writing its target file.

<a id="loretex.pipeline.assembly.assemble"></a>

### loretex.pipeline.assembly.assemble(plan)

Assemble and write a main LaTeX file.

<a id="module-loretex.pipeline.templates"></a>

<a id="templates"></a>

## Templates

Template rendering utilities for LaTeX assembly.

<a id="loretex.pipeline.templates.TemplateContext"></a>

### *class* loretex.pipeline.templates.TemplateContext(content, values)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Context used for simple placeholder replacement.

<a id="loretex.pipeline.templates.TemplateContext.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.pipeline.templates.TemplateContext.values"></a>

#### values *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.pipeline.templates.TemplateContext.as_mapping"></a>

#### as_mapping()

Return the value of each placeholder, where a value named content takes precedence.

<a id="loretex.pipeline.templates.render_template"></a>

### loretex.pipeline.templates.render_template(template_text, context)

Render template by replacing {{key}} placeholders with values.

<a id="loretex.pipeline.templates.load_template"></a>

### loretex.pipeline.templates.load_template(path)

Load a template file from disk.
