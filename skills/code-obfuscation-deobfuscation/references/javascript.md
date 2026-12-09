# Static JavaScript Deobfuscation

1. Check supplied source maps or a bundle's `sourceMappingURL`. Inspect local maps or inline map data as JSON. For a regular map, `sourcesContent` can supply source text, and `mappings` can associate locations even when source text is absent. For an indexed map, check its sections. [JS Reverse Engineering](https://github.com/ChaNg1o1/js-reverse-engineering/blob/main/js-reverse-engineering/SKILL.md#1-source-map-extraction) · [Source map specification](https://tc39.es/ecma426/)
2. Separate bundle structure, minification, and obfuscation. Inspect module boundaries before editing a bundle. Format minified code or apply one AST pass at a time for literal strings or provably dead branches. Rename lexical bindings through the AST with scope and shadowing checks. Treat exports, property names, and dynamic lookups as observable. [Wakaru](https://github.com/pionxzh/wakaru/blob/main/skills/wakaru/SKILL.md) · [Humanify](https://github.com/ajsb85/humanify-skill#how-it-works)
3. Keep each intermediate result and map it back to the original source span. Reparse and compare returns, exceptions, and relevant side effects on small trusted fixtures. Inspect unknown scripts and extracted strings as data.

Read embedded sources from a regular source map without resolving paths or running scripts.

```python
def embedded_sources(source_map):
    names = source_map.get("sources") or []
    contents = source_map.get("sourcesContent") or []
    return [(name, source) for name, source in zip(names, contents) if isinstance(source, str)]

sample = {"sources": ["a.js", "b.js"], "sourcesContent": ["export const n = 1;", None]}
assert embedded_sources(sample) == [("a.js", "export const n = 1;")]
assert embedded_sources({"sources": ["a.js"]}) == []
```
