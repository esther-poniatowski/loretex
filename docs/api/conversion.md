<a id="conversion"></a>

# Conversion

<a id="module-loretex.conversion.config"></a>

<a id="config"></a>

## Config

Configuration models for Markdown-to-LaTeX conversion.

<a id="loretex.conversion.config.HeadingConfig"></a>

### *class* loretex.conversion.config.HeadingConfig(anchor_level=1, commands=<factory>, fallback_command='paragraph', environments=<factory>, emit_first=True)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Heading conversion rules.

<a id="loretex.conversion.config.HeadingConfig.anchor_level"></a>

#### anchor_level *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 1*

<a id="loretex.conversion.config.HeadingConfig.commands"></a>

#### commands *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[int](https://docs.python.org/3/builtins/functions.html#int), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.conversion.config.HeadingConfig.fallback_command"></a>

#### fallback_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'paragraph'*

<a id="loretex.conversion.config.HeadingConfig.environments"></a>

#### environments *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.conversion.config.HeadingConfig.emit_first"></a>

#### emit_first *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="loretex.conversion.config.HeadingConfig.resolve_command"></a>

#### resolve_command(markdown_level)

Resolve Markdown heading level to a LaTeX command.

<a id="loretex.conversion.config.InlineConfig"></a>

### *class* loretex.conversion.config.InlineConfig(bold_command='textbf', italic_command='textit', code_command='texttt', line_break_command='newline', inline_math_template='${content}$', custom_markers=<factory>, texttt_escape_map=<factory>, character_normalization=(('’', "'"), ('≤', '\\\\leq'), ('≥', '\\\\geq'), ('œ', 'oe'), ('–', '-')))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Inline formatting rules.

<a id="loretex.conversion.config.InlineConfig.bold_command"></a>

#### bold_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'textbf'*

<a id="loretex.conversion.config.InlineConfig.italic_command"></a>

#### italic_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'textit'*

<a id="loretex.conversion.config.InlineConfig.code_command"></a>

#### code_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'texttt'*

<a id="loretex.conversion.config.InlineConfig.line_break_command"></a>

#### line_break_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'newline'*

<a id="loretex.conversion.config.InlineConfig.inline_math_template"></a>

#### inline_math_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '${content}$'*

<a id="loretex.conversion.config.InlineConfig.custom_markers"></a>

#### custom_markers *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.conversion.config.InlineConfig.texttt_escape_map"></a>

#### texttt_escape_map *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.conversion.config.InlineConfig.character_normalization"></a>

#### character_normalization *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], ...]* *= (('’', "'"), ('≤', '\\\\leq'), ('≥', '\\\\geq'), ('œ', 'oe'), ('–', '-'))*

<a id="loretex.conversion.config.LinkConfig"></a>

### *class* loretex.conversion.config.LinkConfig(external_link_template='\\\\href{{{url}}}{{{text}}}', url_only_template='\\\\url{{{url}}}', autolink_template='\\\\url{{{url}}}', internal_ref_template='\\\\ref{{{label}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Markdown link conversion rules.

<a id="loretex.conversion.config.LinkConfig.external_link_template"></a>

#### external_link_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\href{{{url}}}{{{text}}}'*

<a id="loretex.conversion.config.LinkConfig.url_only_template"></a>

#### url_only_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\url{{{url}}}'*

<a id="loretex.conversion.config.LinkConfig.autolink_template"></a>

#### autolink_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\url{{{url}}}'*

<a id="loretex.conversion.config.LinkConfig.internal_ref_template"></a>

#### internal_ref_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="loretex.conversion.config.LinkConfig.format_external"></a>

#### format_external(url, text)

Render a link to a URL under a link text.

<a id="loretex.conversion.config.LinkConfig.format_url_only"></a>

#### format_url_only(url)

Render a link whose text is its URL.

<a id="loretex.conversion.config.LinkConfig.format_autolink"></a>

#### format_autolink(url)

Render a URL written between angle brackets.

<a id="loretex.conversion.config.LinkConfig.format_internal"></a>

#### format_internal(label)

Render a reference to a label of the document.

<a id="loretex.conversion.config.CrossReferenceConfig"></a>

### *class* loretex.conversion.config.CrossReferenceConfig(prefixes=(), template='\\\\ref{{{label}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Direct target tokens rendered as LaTeX cross-references.

<a id="loretex.conversion.config.CrossReferenceConfig.prefixes"></a>

#### prefixes *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="loretex.conversion.config.CrossReferenceConfig.template"></a>

#### template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="loretex.conversion.config.CrossReferenceConfig.format"></a>

#### format(label)

Render one full target label, including its configured prefix.

<a id="loretex.conversion.config.CitationConfig"></a>

### *class* loretex.conversion.config.CitationConfig(cite_template='\\\\cite{{{keys}}}', cite_with_locator_template='\\\\cite[{locator}]{{{keys}}}', separator=',', multi_cite_separator=' ')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Markdown citation conversion rules.

<a id="loretex.conversion.config.CitationConfig.cite_template"></a>

#### cite_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\cite{{{keys}}}'*

<a id="loretex.conversion.config.CitationConfig.cite_with_locator_template"></a>

#### cite_with_locator_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\cite[{locator}]{{{keys}}}'*

<a id="loretex.conversion.config.CitationConfig.separator"></a>

#### separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ','*

<a id="loretex.conversion.config.CitationConfig.multi_cite_separator"></a>

#### multi_cite_separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ' '*

<a id="loretex.conversion.config.CitationConfig.format_citation"></a>

#### format_citation(keys)

Render one citation of several keys, joined by the separator.

<a id="loretex.conversion.config.CitationConfig.format_citation_with_locator"></a>

#### format_citation_with_locator(keys, locator)

Render one citation of several keys with a locator, such as a page.

<a id="loretex.conversion.config.FootnoteConfig"></a>

### *class* loretex.conversion.config.FootnoteConfig(footnote_template='\\\\footnote{{{text}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Markdown footnote conversion rules.

<a id="loretex.conversion.config.FootnoteConfig.footnote_template"></a>

#### footnote_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\footnote{{{text}}}'*

<a id="loretex.conversion.config.FootnoteConfig.format_footnote"></a>

#### format_footnote(text)

Render the text of a footnote at the place of its reference.

<a id="loretex.conversion.config.ImageConfig"></a>

### *class* loretex.conversion.config.ImageConfig(path_prefix='../figures-pdfs', path_suffix='.pdf', width_unit='\\\\htmlpx', include_command='\\\\includegraphics', block_template='\\\\\\\\begin{{center}}\\\\n{include_command}[width={width}{unit}]{{{path_prefix}/{source}{path_suffix}}}\\\\n\\\\\\\\end{{center}}', base_dir=None, validate_paths=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Image conversion rules.

<a id="loretex.conversion.config.ImageConfig.path_prefix"></a>

#### path_prefix *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '../figures-pdfs'*

<a id="loretex.conversion.config.ImageConfig.path_suffix"></a>

#### path_suffix *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '.pdf'*

<a id="loretex.conversion.config.ImageConfig.width_unit"></a>

#### width_unit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\htmlpx'*

<a id="loretex.conversion.config.ImageConfig.include_command"></a>

#### include_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\includegraphics'*

<a id="loretex.conversion.config.ImageConfig.block_template"></a>

#### block_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\\\\\begin{{center}}\\\\n{include_command}[width={width}{unit}]{{{path_prefix}/{source}{path_suffix}}}\\\\n\\\\\\\\end{{center}}'*

<a id="loretex.conversion.config.ImageConfig.base_dir"></a>

#### base_dir *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="loretex.conversion.config.ImageConfig.validate_paths"></a>

#### validate_paths *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="loretex.conversion.config.ImageConfig.format_block"></a>

#### format_block(source_path, width_px)

Render an image, and warn if the paths are validated and the file does not exist.

* **Parameters:**
  * **source_path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path of the image, without the prefix and the suffix of the configuration.
  * **width_px** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Width of the image, in pixels.
* **Returns:**
  LaTeX block that includes the image.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.config.ListConfig"></a>

### *class* loretex.conversion.config.ListConfig(unordered_environment='itemize', ordered_environment='enumerate')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

List environment rules.

<a id="loretex.conversion.config.ListConfig.unordered_environment"></a>

#### unordered_environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'itemize'*

<a id="loretex.conversion.config.ListConfig.ordered_environment"></a>

#### ordered_environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'enumerate'*

<a id="loretex.conversion.config.CodeBlockConfig"></a>

### *class* loretex.conversion.config.CodeBlockConfig(environment='lstlisting', options_template=None, passthrough_languages=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Code block environment rules.

<a id="loretex.conversion.config.CodeBlockConfig.environment"></a>

#### environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'lstlisting'*

<a id="loretex.conversion.config.CodeBlockConfig.options_template"></a>

#### options_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="loretex.conversion.config.CodeBlockConfig.passthrough_languages"></a>

#### passthrough_languages *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="loretex.conversion.config.CodeBlockConfig.is_passthrough"></a>

#### is_passthrough(language)

Return whether a fenced language passes through without a wrapper.

<a id="loretex.conversion.config.CodeBlockConfig.begin"></a>

#### begin(language)

Open the environment of a code block, with the options that the language fills.

<a id="loretex.conversion.config.CodeBlockConfig.end"></a>

#### end()

Close the environment of a code block.

<a id="loretex.conversion.config.HorizontalRuleConfig"></a>

### *class* loretex.conversion.config.HorizontalRuleConfig(template='\\\\hrule')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Horizontal rule rendering rules.

<a id="loretex.conversion.config.HorizontalRuleConfig.template"></a>

#### template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\hrule'*

<a id="loretex.conversion.config.HorizontalRuleConfig.render"></a>

#### render()

Return the LaTeX command of a horizontal rule.

<a id="loretex.conversion.config.CalloutConfig"></a>

### *class* loretex.conversion.config.CalloutConfig(environment_map=<factory>, default_environment_template='{type}box', title_template='[{title}]', type_normalization='lower')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Callout conversion rules.

<a id="loretex.conversion.config.CalloutConfig.environment_map"></a>

#### environment_map *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.conversion.config.CalloutConfig.default_environment_template"></a>

#### default_environment_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '{type}box'*

<a id="loretex.conversion.config.CalloutConfig.title_template"></a>

#### title_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= '[{title}]'*

<a id="loretex.conversion.config.CalloutConfig.type_normalization"></a>

#### type_normalization *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'lower'*

<a id="loretex.conversion.config.CalloutConfig.normalize_type"></a>

#### normalize_type(callout_type)

Change the case of a callout type as the configuration requires.

<a id="loretex.conversion.config.CalloutConfig.resolve_environment"></a>

#### resolve_environment(callout_type)

Resolve a callout type to its LaTeX environment.

The map is read with the normalized type, then with the type as written. A type absent from
the map takes the default template.

<a id="loretex.conversion.config.TableConfig"></a>

### *class* loretex.conversion.config.TableConfig(environment='tabular', include_hlines=True, multicolumn_align='c', multirow_command='multirow')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Table rendering rules.

<a id="loretex.conversion.config.TableConfig.environment"></a>

#### environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'tabular'*

<a id="loretex.conversion.config.TableConfig.include_hlines"></a>

#### include_hlines *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="loretex.conversion.config.TableConfig.multicolumn_align"></a>

#### multicolumn_align *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'c'*

<a id="loretex.conversion.config.TableConfig.multirow_command"></a>

#### multirow_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'multirow'*

<a id="loretex.conversion.config.ParsingConfig"></a>

### *class* loretex.conversion.config.ParsingConfig(strip_yaml_front_matter=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parsing behavior options.

<a id="loretex.conversion.config.ParsingConfig.strip_yaml_front_matter"></a>

#### strip_yaml_front_matter *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="loretex.conversion.config.MathConfig"></a>

### *class* loretex.conversion.config.MathConfig(block_style='dollars', label_template='\\\\label{{{label}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Math conversion rules.

<a id="loretex.conversion.config.MathConfig.block_style"></a>

#### block_style *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'dollars'*

<a id="loretex.conversion.config.MathConfig.label_template"></a>

#### label_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\label{{{label}}}'*

<a id="loretex.conversion.config.MathConfig.format_block"></a>

#### format_block(content, label=None)

Render a display equation, in a numbered environment if it has a label.

<a id="loretex.conversion.config.LabelConfig"></a>

### *class* loretex.conversion.config.LabelConfig(auto_label_headings=False, label_template='\\\\label{{{label}}}', label_prefix='', label_separator='-')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Heading label generation rules.

<a id="loretex.conversion.config.LabelConfig.auto_label_headings"></a>

#### auto_label_headings *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="loretex.conversion.config.LabelConfig.label_template"></a>

#### label_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\label{{{label}}}'*

<a id="loretex.conversion.config.LabelConfig.label_prefix"></a>

#### label_prefix *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="loretex.conversion.config.LabelConfig.label_separator"></a>

#### label_separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '-'*

<a id="loretex.conversion.config.WikiLinkConfig"></a>

### *class* loretex.conversion.config.WikiLinkConfig(link_template='\\\\ref{{{label}}}', alias_template='\\\\ref{{{label}}}', label_separator='-')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Wiki-link conversion rules.

<a id="loretex.conversion.config.WikiLinkConfig.link_template"></a>

#### link_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="loretex.conversion.config.WikiLinkConfig.alias_template"></a>

#### alias_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="loretex.conversion.config.WikiLinkConfig.label_separator"></a>

#### label_separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '-'*

<a id="loretex.conversion.config.WikiLinkConfig.format_link"></a>

#### format_link(label)

Render a wiki link without an alias.

<a id="loretex.conversion.config.WikiLinkConfig.format_alias"></a>

#### format_alias(label, \_alias)

Render a wiki link with an alias, which the template does not receive.

<a id="loretex.conversion.config.Substitution"></a>

### *class* loretex.conversion.config.Substitution(pattern, replacement)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Regular-expression substitution applied to the converted LaTeX of a document.

<a id="loretex.conversion.config.Substitution.pattern"></a>

#### pattern *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.config.Substitution.replacement"></a>

#### replacement *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.config.ConversionConfig"></a>

### *class* loretex.conversion.config.ConversionConfig(headings=<factory>, inline=<factory>, links=<factory>, cross_references=<factory>, citations=<factory>, footnotes=<factory>, images=<factory>, lists=<factory>, code_blocks=<factory>, horizontal_rule=<factory>, callouts=<factory>, tables=<factory>, parsing=<factory>, math=<factory>, labels=<factory>, wiki_links=<factory>, substitutions=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Aggregate configuration for Markdown-to-LaTeX conversion.

<a id="loretex.conversion.config.ConversionConfig.headings"></a>

#### headings *: [HeadingConfig](#loretex.conversion.config.HeadingConfig)*

<a id="loretex.conversion.config.ConversionConfig.inline"></a>

#### inline *: [InlineConfig](#loretex.conversion.config.InlineConfig)*

<a id="loretex.conversion.config.ConversionConfig.links"></a>

#### links *: [LinkConfig](#loretex.conversion.config.LinkConfig)*

<a id="loretex.conversion.config.ConversionConfig.cross_references"></a>

#### cross_references *: [CrossReferenceConfig](#loretex.conversion.config.CrossReferenceConfig)*

<a id="loretex.conversion.config.ConversionConfig.citations"></a>

#### citations *: [CitationConfig](#loretex.conversion.config.CitationConfig)*

<a id="loretex.conversion.config.ConversionConfig.footnotes"></a>

#### footnotes *: [FootnoteConfig](#loretex.conversion.config.FootnoteConfig)*

<a id="loretex.conversion.config.ConversionConfig.images"></a>

#### images *: [ImageConfig](#loretex.conversion.config.ImageConfig)*

<a id="loretex.conversion.config.ConversionConfig.lists"></a>

#### lists *: [ListConfig](#loretex.conversion.config.ListConfig)*

<a id="loretex.conversion.config.ConversionConfig.code_blocks"></a>

#### code_blocks *: [CodeBlockConfig](#loretex.conversion.config.CodeBlockConfig)*

<a id="loretex.conversion.config.ConversionConfig.horizontal_rule"></a>

#### horizontal_rule *: [HorizontalRuleConfig](#loretex.conversion.config.HorizontalRuleConfig)*

<a id="loretex.conversion.config.ConversionConfig.callouts"></a>

#### callouts *: [CalloutConfig](#loretex.conversion.config.CalloutConfig)*

<a id="loretex.conversion.config.ConversionConfig.tables"></a>

#### tables *: [TableConfig](#loretex.conversion.config.TableConfig)*

<a id="loretex.conversion.config.ConversionConfig.parsing"></a>

#### parsing *: [ParsingConfig](#loretex.conversion.config.ParsingConfig)*

<a id="loretex.conversion.config.ConversionConfig.math"></a>

#### math *: [MathConfig](#loretex.conversion.config.MathConfig)*

<a id="loretex.conversion.config.ConversionConfig.labels"></a>

#### labels *: [LabelConfig](#loretex.conversion.config.LabelConfig)*

<a id="loretex.conversion.config.ConversionConfig.wiki_links"></a>

#### wiki_links *: [WikiLinkConfig](#loretex.conversion.config.WikiLinkConfig)*

<a id="loretex.conversion.config.ConversionConfig.substitutions"></a>

#### substitutions *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Substitution](#loretex.conversion.config.Substitution), ...]* *= ()*

<a id="loretex.conversion.config.ConversionConfig.from_dict"></a>

#### *classmethod* from_dict(data)

Build a configuration from a mapping of sections, where a missing key keeps its default.

* **Parameters:**
  **data** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Any* *]*  *|* *None*) – Sections of the configuration, under the names of the attributes.
* **Returns:**
  Configuration with its values coerced.
* **Return type:**
  [ConversionConfig](#loretex.conversion.config.ConversionConfig)

<a id="loretex.conversion.config.ConversionConfig.to_dict"></a>

#### to_dict()

<a id="loretex.conversion.config.ConversionConfig.with_overrides"></a>

#### with_overrides(overrides)

Return a configuration where the overrides replace the current values, key by key.

<a id="loretex.conversion.config.has_anchor_override"></a>

### loretex.conversion.config.has_anchor_override(data)

Check whether a config mapping already specifies headings.anchor_level.

<a id="module-loretex.conversion.constants"></a>

<a id="constants"></a>

## Constants

Default constants for the loretex Markdown-to-LaTeX conversion engine.

<a id="loretex.conversion.constants.TAB_WIDTH"></a>

### loretex.conversion.constants.TAB_WIDTH *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 4*

Number of spaces equivalent to one tab character.

<a id="loretex.conversion.constants.DEFAULT_SECTION_COMMANDS"></a>

### loretex.conversion.constants.DEFAULT_SECTION_COMMANDS *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[int](https://docs.python.org/3/builtins/functions.html#int), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {1: 'section', 2: 'subsection', 3: 'subsubsection', 4: 'paragraph'}*

Mapping from relative heading level to LaTeX section command.

<a id="loretex.conversion.constants.DEFAULT_TEXTTT_ESCAPE_MAP"></a>

### loretex.conversion.constants.DEFAULT_TEXTTT_ESCAPE_MAP *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {'#': '\\\\#', '$': '\\\\$', '%': '\\\\%', '&': '\\\\&', '\\\\': '\\\\textbackslash{}', '^': '\\\\textasciicircum{}', '_': '\\\\_', '{': '\\\\{', '}': '\\\\}', '~': '\\\\textasciitilde{}'}*

Escape sequences for special characters inside  exttt{}.

<a id="loretex.conversion.constants.DEFAULT_CHARACTER_NORMALIZATION"></a>

### loretex.conversion.constants.DEFAULT_CHARACTER_NORMALIZATION *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], ...]* *= (('’', "'"), ('≤', '\\\\leq'), ('≥', '\\\\geq'), ('œ', 'oe'), ('–', '-'))*

Replacement pairs for typographic character normalization.

<a id="loretex.conversion.constants.DEFAULT_FIGURES_PDF_PATH"></a>

### loretex.conversion.constants.DEFAULT_FIGURES_PDF_PATH *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '../figures-pdfs'*

Default path prefix for PDF figure includes.

<a id="loretex.conversion.constants.DEFAULT_CALLOUT_ENV_TEMPLATE"></a>

### loretex.conversion.constants.DEFAULT_CALLOUT_ENV_TEMPLATE *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '{type}box'*

Template used to build LaTeX environments from callout types.

<a id="loretex.conversion.constants.DEFAULT_IMAGE_BLOCK_TEMPLATE"></a>

### loretex.conversion.constants.DEFAULT_IMAGE_BLOCK_TEMPLATE *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\\\\\begin{{center}}\\\\n{include_command}[width={width}{unit}]{{{path_prefix}/{source}{path_suffix}}}\\\\n\\\\\\\\end{{center}}'*

Default LaTeX block template for image includes.

<a id="module-loretex.conversion.engine"></a>

<a id="engine"></a>

## Engine

Conversion engine entry points.

<a id="loretex.conversion.engine.ConversionResult"></a>

### *class* loretex.conversion.engine.ConversionResult(latex, first_heading)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Rendered body and first-heading metadata from one parsed document.

<a id="loretex.conversion.engine.ConversionResult.latex"></a>

#### latex *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.engine.ConversionResult.first_heading"></a>

#### first_heading *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.conversion.engine.MarkdownToLaTeXConverter"></a>

### *class* loretex.conversion.engine.MarkdownToLaTeXConverter(parser=None, generator=None, config=None, transforms=None, transform_names=None, transform_registry=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Main converter orchestrating the transformation.

<a id="loretex.conversion.engine.MarkdownToLaTeXConverter.convert_string"></a>

#### convert_string(source, overrides=None)

Convert Markdown string to LaTeX.

* **Parameters:**
  * **source** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Markdown source content.
  * **overrides** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*object*](https://docs.python.org/3/builtins/functions.html#object) *]* *,* *optional*) – Partial conversion configuration overrides.
* **Returns:**
  Converted LaTeX.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.engine.MarkdownToLaTeXConverter.convert_result"></a>

#### convert_result(source, overrides=None)

Convert source once and return its body with rendered heading metadata.

<a id="loretex.conversion.engine.convert_string"></a>

### loretex.conversion.engine.convert_string(source, config=None, overrides=None)

Convenience helper for converting Markdown to LaTeX.

This is a thin wrapper that delegates to
[`MarkdownToLaTeXConverter.convert_string()`](#loretex.conversion.engine.MarkdownToLaTeXConverter.convert_string), the single authoritative
conversion path.  Prefer `loretex.api.convert_string` for new code.

<a id="module-loretex.conversion.exceptions"></a>

<a id="exceptions"></a>

## Exceptions

Custom exception hierarchy for loretex conversion errors.

<a id="loretex.conversion.exceptions.LoretexError"></a>

### *exception* loretex.conversion.exceptions.LoretexError(message, \*\*context)

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

Base exception for loretex errors.

* **Parameters:**
  * **message** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Human-readable error description.
  * **\*\*context** (*Any*) – Additional context about the error (line number, content, etc.).

<a id="loretex.conversion.exceptions.LoretexError.context"></a>

#### context

Additional context passed to the exception.

* **Type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any]

<a id="loretex.conversion.exceptions.LoretexError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 1*

<a id="loretex.conversion.exceptions.ConversionError"></a>

### *exception* loretex.conversion.exceptions.ConversionError(message, \*\*context)

Bases: [`LoretexError`](#loretex.conversion.exceptions.LoretexError)

Raised when conversion fails.

<a id="loretex.conversion.exceptions.OverwriteError"></a>

### *exception* loretex.conversion.exceptions.OverwriteError(message, \*\*context)

Bases: [`LoretexError`](#loretex.conversion.exceptions.LoretexError)

Raised when an output would overwrite an input of the conversion, without `--force`.

An input, such as the Markdown source, the spec, the template or a conversion config, is not
derived by loretex and cannot be regenerated, unlike a generated `.tex` file.

<a id="loretex.conversion.exceptions.OverwriteError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 2*

<a id="loretex.conversion.exceptions.ParsingError"></a>

### *exception* loretex.conversion.exceptions.ParsingError(message, \*\*context)

Bases: [`ConversionError`](#loretex.conversion.exceptions.ConversionError)

Raised when parsing encounters invalid Markdown syntax.

* **Parameters:**
  * **message** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Description of the parsing failure.
  * **line** ([*int*](https://docs.python.org/3/builtins/functions.html#int) *,* *optional*) – Line number where the error occurred.
  * **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *optional*) – The problematic content.

<a id="loretex.conversion.exceptions.ParsingError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 2*

<a id="loretex.conversion.exceptions.InvalidCodeFenceError"></a>

### *exception* loretex.conversion.exceptions.InvalidCodeFenceError(line, content)

Bases: [`ParsingError`](#loretex.conversion.exceptions.ParsingError)

Raised when a code fence is malformed.

<a id="loretex.conversion.exceptions.InvalidMathBlockError"></a>

### *exception* loretex.conversion.exceptions.InvalidMathBlockError(line, content)

Bases: [`ParsingError`](#loretex.conversion.exceptions.ParsingError)

Raised when a display-math block has no closing delimiter.

<a id="loretex.conversion.exceptions.InvalidCalloutError"></a>

### *exception* loretex.conversion.exceptions.InvalidCalloutError(line, content)

Bases: [`ParsingError`](#loretex.conversion.exceptions.ParsingError)

Raised when a callout header is malformed.

<a id="loretex.conversion.exceptions.InvalidHeadingError"></a>

### *exception* loretex.conversion.exceptions.InvalidHeadingError(line, content)

Bases: [`ParsingError`](#loretex.conversion.exceptions.ParsingError)

Raised when a heading line is malformed.

<a id="loretex.conversion.exceptions.InvalidListError"></a>

### *exception* loretex.conversion.exceptions.InvalidListError(line, content)

Bases: [`ParsingError`](#loretex.conversion.exceptions.ParsingError)

Raised when a list structure is malformed.

<a id="loretex.conversion.exceptions.InvalidImageError"></a>

### *exception* loretex.conversion.exceptions.InvalidImageError(line, content)

Bases: [`ParsingError`](#loretex.conversion.exceptions.ParsingError)

Raised when an image tag is malformed.

<a id="module-loretex.conversion.generator"></a>

<a id="generator"></a>

## Generator

LaTeX generation from AST.

<a id="loretex.conversion.generator.LaTeXGenerator"></a>

### *class* loretex.conversion.generator.LaTeXGenerator(config=None, inline_transformer=None)

Bases: [`NodeVisitor`](#loretex.conversion.nodes.NodeVisitor)

Generate LaTeX output from AST nodes.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_document"></a>

#### visit_document(node)

Generate LaTeX for the full document.

<a id="loretex.conversion.generator.LaTeXGenerator.render_inline"></a>

#### render_inline(text)

Render inline Markdown under the generator’s effective configuration.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_section"></a>

#### visit_section(node)

Convert heading to LaTeX sectioning command.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_paragraph"></a>

#### visit_paragraph(node)

Convert paragraph to LaTeX with inline formatting.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_list"></a>

#### visit_list(node)

Convert list to itemize or enumerate environment.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_list_item"></a>

#### visit_list_item(node)

Convert list item to LaTeX item.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_code_block"></a>

#### visit_code_block(node)

Convert fenced code block to configured environment.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_horizontal_rule"></a>

#### visit_horizontal_rule(node)

Convert horizontal rule to LaTeX rule.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_math_block"></a>

#### visit_math_block(node)

Convert block math to configured LaTeX.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_callout"></a>

#### visit_callout(node)

Convert callout to custom LaTeX environment.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_image"></a>

#### visit_image(node)

Convert image node to LaTeX includegraphics.

<a id="loretex.conversion.generator.LaTeXGenerator.visit_table"></a>

#### visit_table(node)

Convert table node to LaTeX tabular environment.

<a id="module-loretex.conversion.inline"></a>

<a id="inline"></a>

## Inline

Inline Markdown-to-LaTeX transformations.

<a id="loretex.conversion.inline.InlineTransformer"></a>

### *class* loretex.conversion.inline.InlineTransformer(config=None, footnotes_map=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Apply inline Markdown transformations to LaTeX.

<a id="loretex.conversion.inline.InlineTransformer.convert"></a>

#### convert(text)

Convert inline Markdown syntax to LaTeX.

* **Parameters:**
  **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw text containing inline Markdown.
* **Returns:**
  Text with inline Markdown converted to LaTeX.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="module-loretex.conversion.labels"></a>

<a id="labels"></a>

## Labels

Label normalization helpers.

<a id="loretex.conversion.labels.slugify"></a>

### loretex.conversion.labels.slugify(text, separator='-')

Normalize a text into a label.

* **Parameters:**
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Text to normalize, such as the title of a heading.
  * **separator** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Character that replaces each run of non-alphanumeric characters.
* **Returns:**
  Text in lower case, without a separator at either end.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="module-loretex.conversion.nodes"></a>

<a id="nodes"></a>

## Nodes

AST node definitions for Markdown-to-LaTeX conversion.

<a id="loretex.conversion.nodes.Node"></a>

### *class* loretex.conversion.nodes.Node

Bases: [`ABC`](https://docs.python.org/3/library/abc.html#abc.ABC)

Abstract base for all AST nodes.

All AST nodes must implement the visitor pattern via the accept method.

<a id="loretex.conversion.nodes.Node.accept"></a>

#### *abstractmethod* accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.Document"></a>

### *class* loretex.conversion.nodes.Document(children=<factory>)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Root node containing document structure.

<a id="loretex.conversion.nodes.Document.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Node](#loretex.conversion.nodes.Node)]*

<a id="loretex.conversion.nodes.Document.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.Section"></a>

### *class* loretex.conversion.nodes.Section(level, title)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Section node (h1, h2, h3 → section, subsection, subsubsection).

<a id="loretex.conversion.nodes.Section.level"></a>

#### level *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="loretex.conversion.nodes.Section.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.nodes.Section.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.Paragraph"></a>

### *class* loretex.conversion.nodes.Paragraph(content)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Paragraph containing plain text.

<a id="loretex.conversion.nodes.Paragraph.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.nodes.Paragraph.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.List"></a>

### *class* loretex.conversion.nodes.List(ordered, items=<factory>)

Bases: [`Node`](#loretex.conversion.nodes.Node)

List node (ordered or unordered).

<a id="loretex.conversion.nodes.List.ordered"></a>

#### ordered *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="loretex.conversion.nodes.List.items"></a>

#### items *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[ListItem](#loretex.conversion.nodes.ListItem)]*

<a id="loretex.conversion.nodes.List.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.ListItem"></a>

### *class* loretex.conversion.nodes.ListItem(content=<factory>)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Individual list item.

<a id="loretex.conversion.nodes.ListItem.content"></a>

#### content *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Node](#loretex.conversion.nodes.Node)]*

<a id="loretex.conversion.nodes.ListItem.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.CodeBlock"></a>

### *class* loretex.conversion.nodes.CodeBlock(language, content)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Fenced code block.

<a id="loretex.conversion.nodes.CodeBlock.language"></a>

#### language *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.conversion.nodes.CodeBlock.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.nodes.CodeBlock.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.HorizontalRule"></a>

### *class* loretex.conversion.nodes.HorizontalRule

Bases: [`Node`](#loretex.conversion.nodes.Node)

Horizontal rule block.

<a id="loretex.conversion.nodes.HorizontalRule.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.MathBlock"></a>

### *class* loretex.conversion.nodes.MathBlock(content, label=None, paragraph_break_before=True, paragraph_break_after=True)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Block math expression.

<a id="loretex.conversion.nodes.MathBlock.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.nodes.MathBlock.label"></a>

#### label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="loretex.conversion.nodes.MathBlock.paragraph_break_before"></a>

#### paragraph_break_before *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="loretex.conversion.nodes.MathBlock.paragraph_break_after"></a>

#### paragraph_break_after *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="loretex.conversion.nodes.MathBlock.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.Callout"></a>

### *class* loretex.conversion.nodes.Callout(callout_type, title, children=<factory>)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Callout block with an optional title.

<a id="loretex.conversion.nodes.Callout.callout_type"></a>

#### callout_type *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.nodes.Callout.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.conversion.nodes.Callout.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Node](#loretex.conversion.nodes.Node)]*

<a id="loretex.conversion.nodes.Callout.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.Image"></a>

### *class* loretex.conversion.nodes.Image(source_path, width_px)

Bases: [`Node`](#loretex.conversion.nodes.Node)

HTML image tag converted to LaTeX includegraphics.

<a id="loretex.conversion.nodes.Image.source_path"></a>

#### source_path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.conversion.nodes.Image.width_px"></a>

#### width_px *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="loretex.conversion.nodes.Image.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.Table"></a>

### *class* loretex.conversion.nodes.Table(alignments, header, rows)

Bases: [`Node`](#loretex.conversion.nodes.Node)

Table with header and body rows.

<a id="loretex.conversion.nodes.Table.alignments"></a>

#### alignments *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.conversion.nodes.Table.header"></a>

#### header *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="loretex.conversion.nodes.Table.rows"></a>

#### rows *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]]*

<a id="loretex.conversion.nodes.Table.accept"></a>

#### accept(visitor)

Accept a visitor for transformation.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#loretex.conversion.nodes.NodeVisitor)) – Visitor implementing transformation logic.
* **Returns:**
  Transformed output (typically LaTeX).
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="loretex.conversion.nodes.NodeVisitor"></a>

### *class* loretex.conversion.nodes.NodeVisitor

Bases: [`ABC`](https://docs.python.org/3/library/abc.html#abc.ABC)

Abstract visitor for traversing and transforming AST.

Implementations should provide concrete visit methods for each node type.

<a id="loretex.conversion.nodes.NodeVisitor.visit_document"></a>

#### *abstractmethod* visit_document(node)

Visit document node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_section"></a>

#### *abstractmethod* visit_section(node)

Visit section node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_paragraph"></a>

#### *abstractmethod* visit_paragraph(node)

Visit paragraph node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_list"></a>

#### *abstractmethod* visit_list(node)

Visit list node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_list_item"></a>

#### *abstractmethod* visit_list_item(node)

Visit list item node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_code_block"></a>

#### *abstractmethod* visit_code_block(node)

Visit code block node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_horizontal_rule"></a>

#### *abstractmethod* visit_horizontal_rule(node)

Visit horizontal rule node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_math_block"></a>

#### *abstractmethod* visit_math_block(node)

Visit math block node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_callout"></a>

#### *abstractmethod* visit_callout(node)

Visit callout node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_image"></a>

#### *abstractmethod* visit_image(node)

Visit image node.

<a id="loretex.conversion.nodes.NodeVisitor.visit_table"></a>

#### *abstractmethod* visit_table(node)

Visit table node.

<a id="module-loretex.conversion.parser"></a>

<a id="parser"></a>

## Parser

Markdown parser producing an AST for conversion.

<a id="loretex.conversion.parser.MarkdownParser"></a>

### *class* loretex.conversion.parser.MarkdownParser

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse Markdown text into an AST.

<a id="loretex.conversion.parser.MarkdownParser.parse"></a>

#### parse(source)

Parse Markdown source into AST.

* **Parameters:**
  **source** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw Markdown source.
* **Returns:**
  Parsed document node.
* **Return type:**
  [Document](#loretex.conversion.nodes.Document)

<a id="module-loretex.conversion.registry"></a>

<a id="registry"></a>

## Registry

Registry for conversion transforms.

The module-level `_TRANSFORMS` dict acts as the default global registry.
Use [`clear_transforms()`](#loretex.conversion.registry.clear_transforms) (or [`snapshot_transforms()`](#loretex.conversion.registry.snapshot_transforms) /
[`restore_transforms()`](#loretex.conversion.registry.restore_transforms)) for test isolation and lifecycle control.

<a id="loretex.conversion.registry.TransformRegistry"></a>

### *class* loretex.conversion.registry.TransformRegistry(transforms=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Explicit registry for named AST transforms.

<a id="loretex.conversion.registry.TransformRegistry.register"></a>

#### register(name, transform, \*, overwrite=False)

Store a transform under a name.

* **Raises:**
  [**KeyError**](https://docs.python.org/3/builtins/exceptions.html#KeyError) – If the name is registered and overwrite is false.

<a id="loretex.conversion.registry.TransformRegistry.get"></a>

#### get(name)

Return the transform registered under a name.

* **Raises:**
  [**KeyError**](https://docs.python.org/3/builtins/exceptions.html#KeyError) – If the name is not registered.

<a id="loretex.conversion.registry.TransformRegistry.list"></a>

#### list()

Return the registered names in alphabetical order.

<a id="loretex.conversion.registry.TransformRegistry.resolve"></a>

#### resolve(names)

Return the transforms of several names, in the order of the names.

<a id="loretex.conversion.registry.TransformRegistry.clear"></a>

#### clear()

Remove every registered transform.

<a id="loretex.conversion.registry.TransformRegistry.snapshot"></a>

#### snapshot()

Return a shallow copy of the registered transforms.

<a id="loretex.conversion.registry.TransformRegistry.restore"></a>

#### restore(snapshot)

Replace the registered transforms with those of a snapshot.

<a id="loretex.conversion.registry.register_transform"></a>

### loretex.conversion.registry.register_transform(name, transform, \*, overwrite=False)

Register a transform by name.

<a id="loretex.conversion.registry.get_transform"></a>

### loretex.conversion.registry.get_transform(name)

Retrieve a transform by name.

<a id="loretex.conversion.registry.list_transforms"></a>

### loretex.conversion.registry.list_transforms()

List registered transform names.

<a id="loretex.conversion.registry.resolve_transforms"></a>

### loretex.conversion.registry.resolve_transforms(names)

Resolve names into transform callables.

<a id="loretex.conversion.registry.clear_transforms"></a>

### loretex.conversion.registry.clear_transforms()

Remove all registered transforms.

Useful in test teardown to prevent cross-test pollution.

<a id="loretex.conversion.registry.snapshot_transforms"></a>

### loretex.conversion.registry.snapshot_transforms()

Return a shallow copy of the current registry.

Pair with [`restore_transforms()`](#loretex.conversion.registry.restore_transforms) for save/restore semantics in tests.

<a id="loretex.conversion.registry.restore_transforms"></a>

### loretex.conversion.registry.restore_transforms(snapshot)

Replace the global registry with a previous snapshot.

<a id="loretex.conversion.registry.get_default_registry"></a>

### loretex.conversion.registry.get_default_registry()

Return the process-local default transform registry.

<a id="module-loretex.conversion.transforms"></a>

<a id="transforms"></a>

## Transforms

Transformation pipeline for AST manipulation.

<a id="loretex.conversion.transforms.Transform"></a>

### *class* loretex.conversion.transforms.Transform(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Callable transform that returns a new Document.

<a id="loretex.conversion.transforms.apply_transforms"></a>

### loretex.conversion.transforms.apply_transforms(document, transforms)

Apply transforms sequentially to the document.
