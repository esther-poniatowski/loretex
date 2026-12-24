# ADR 0002: Tool name

**Status**: Accepted, 2026-12-24; amended 2026-12-24 (no alias)

---

## Problem Statement

The name Loretex names the LaTeX output only. Under the [shared document model](0001-shared-document-model.md), LaTeX becomes one writer among others. Therefore, the name misstates the function of the tool: the conversion between document formats. A rename costs work in every consumer: each build calls the command by name, each specification file carries the name, and each environment pins the package by name.

**Questions to be addressed**:

1. Which name states a conversion between document formats?
2. How do the consumers move to the new name without a break?

---

## Decision Drivers

- **Accuracy**: the name states a change of form between document formats, not one output format.
- **Distinctness**: the stem of the name occurs in no repository of the ecosystem. The name also avoids an opening E followed closely by a K, a pattern of several existing tools that the brief of the rename excludes.
- **Consistency**: the name follows the Greek roots of the other tools of the ecosystem.
- **Migration cost**: a consumer pinned to an earlier commit keeps working, and a consumer that raises its pin changes only its pin, its build command and the name of its specification file.

---

## Considered Options

The [name scan](../internals/design-assessment.md#^name-scan) lists the six candidates with their sources and the hits of their stems.

1. **Metaplasmos**: from μεταπλασμός, a change of form while the substance stays.
2. **Metaphrasis**: from μετάφρασις, rendering into another form of expression.
3. **Metagraphe**: from μεταγραφή, transcription.
4. **Antigraphon**: from ἀντίγραφον, a copy.
5. **Diaskeue**: from διασκευή, the adaptation of a text.
6. **Metagoge**: from μεταγωγή, a transfer.

---

## Analysis of Options

### Individual Assessment

1. **Metaplasmos**
   - Pros: accuracy, since the content of a document stays while its form changes; no hit of its stem.
2. **Metaphrasis**
   - Pros: accuracy.
   - Cons: distinctness, since it shares `-phrasis` with Ekphrasis.
3. **Metagraphe**
   - Cons:
     - accuracy: transcription names a copy into another script, a narrower change than a change of form;
     - distinctness: the name shares `-graphe` with Anagraphe.
4. **Antigraphon**
   - Cons: accuracy, since it names the copy and not the conversion.
5. **Diaskeue**
   - Cons: accuracy, since it implies editing the content.
6. **Metagoge**
   - Cons: accuracy, since it names a transfer and not a change of form.

### Summary: Comparison by Criteria

Consistency and migration cost are equal for all six candidates, since each is Greek and each rename touches the same sites.

| Driver | Metaplasmos | Metaphrasis | Metagraphe | Antigraphon | Diaskeue | Metagoge |
| --- | --- | --- | --- | --- | --- | --- |
| Accuracy | HIGH (change of form) | HIGH (rendering) | MEDIUM (transcription) | LOW (copy) | LOW (editing) | LOW (transfer) |
| Distinctness | HIGH | MEDIUM (`-phrasis`) | MEDIUM (`-graphe`) | HIGH | HIGH | HIGH |

---

## Conclusions

### Decision

**Chosen option**: Metaplasmos.

**Justification**: it is the only candidate that states a change of form with the content preserved and shares no stem with an existing tool.

### Final Answers

1. **Name.** Metaplasmos names the tool, its Python package, its command and its specification file.
2. **Move of the consumers.** The rename lands as step S6 of the [migration](0001-shared-document-model.md#^migration), after the structural steps. The maintained consumers rename their specification files in the same step, and no alias keeps the name `loretex.yml`: the [amendment of S6](0001-shared-document-model.md#^migration) states why. A consumer pinned to an earlier commit keeps the old name until its pin is raised, and documents that are no longer maintained stay pinned.

---

## Implications

- **Package**: every published identifier of the tool takes the new name, from the Python package and its command to the repository and the documentation site.
- **Consumers**: each consumer that raises its pin changes its build command and the name of its specification file; the [rename sites](../internals/design-assessment.md#^rename-sites) count them.
- **No alias**: the command reads only the new specification file name, so the rename of each maintained specification file lands with the rename of the tool.

---

## See Also

### Related Decisions

- [Shared document model](0001-shared-document-model.md): relates by scheduling the rename as its step S6.
